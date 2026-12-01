---
title: Jenkins 终于有了自己的 zizmor
summary: |
  Dockerfile 有 hadolint，GitHub Actions 有 zizmor，Jenkinsfile 一直没有一个不用跑 Jenkins 就能查语法和安全问题的工具。jenkins-lint 2.x 用 Rust 重写，离线检查语法、Declarative 结构和六类安全问题，2.2 起还能离线检查 step 参数。
tags:
  - Jenkins
  - Pipeline
  - Security
  - Open Source
authors:
  - shenxianpeng
date: 2026-12-01
---

我扫了 GitHub 上 17,470 个公开的 Jenkinsfile 和共享库文件，有 2,105 个带高危问题，其中 1,460 个把密钥直接拼进了 shell 命令。

密钥本身倒没写在文件里，但跑起来以后，它会出现在进程参数里，谁 `ps` 一下都能看到。

这个数字是 jenkins-lint 扫出来的。12 月 1 日它发了 2.2.0，我觉得可以正式说一句：Jenkins 终于有了自己的 zizmor。

![jenkins-lint 检查一个 Jenkinsfile：报出语法错误和安全问题，预览修复再应用](demo.gif)

## 别人家都有

写 Dockerfile 的，基本都知道 [hadolint](https://github.com/hadolint/hadolint)。不用 build 镜像，它直接读 Dockerfile，告诉你哪行没锁版本、哪行 `RUN` 写得有问题。（我之前还[把它塞进了 PyPI](/zh-cn/posts/2026/hadolint-pre-commit/)，可见是真爱）

写 GitHub Actions 的，这两年多半听过 [zizmor](https://github.com/zizmorcore/zizmor)。它专查 workflow 里的安全问题，比如把 PR 标题、分支名这种外人能控制的东西直接塞进 `run:`。2024 年 12 月 Ultralytics 被投毒，[入口就是一个分支名注入](https://snyk.io/blog/ultralytics-ai-pwn-request-supply-chain-attack/)。

Jenkinsfile 呢？

以前想查一个 Jenkinsfile，得把它发给一台 Jenkins，用自带的 Pipeline Linter 接口校验。没有 Jenkins 就没得查。

安全问题更是没人管。Jenkins 只会在构建跑起来以后，在日志里提醒一句 Groovy 插值传了密钥，不安全。这时候密钥已经传过去了。（相当于车开出去了，才告诉你没关车门）

我之前找过一圈，没找到还在维护的、能离线查 Jenkinsfile 的工具，就自己写了一个。

## 从 jenkinsfilelint 到 jenkins-lint

它最早叫 jenkinsfilelint，2025 年 11 月发的第一个版本，只是一个 pre-commit hook，把文件发给你的 Jenkins 去校验。今年 6 月，它[进了 Jenkins 官方组织](/zh-cn/posts/2026/jenkinsfilelint/)。

11 月 18 日的 1.6.0 加了离线模式，11 月 20 日的 1.7.0 加了安全检查。11 月 27 日，项目改名 jenkins-lint，2.0 用 Rust 重写，只剩一个二进制。

从 1.6.0 到 2.2.0，两周发了 8 个版本。（比 Jenkins 的周更版还勤快）

装起来很简单：

```bash
pip install jenkins-lint
jenkins-lint .
```

不需要 Jenkins，不需要 Docker，也不需要 JVM。`pip` 装的就是一个编译好的二进制，Linux、macOS、Windows 都有。不用 Python 的话，也可以[直接下载二进制或用 Docker 镜像](https://jenkinsci.github.io/jenkins-lint/install/)。

## 查安全问题

这部分就是 zizmor 那一套，搬到了 Jenkins 上。每次运行都会查这几类：

| 规则 | 查什么 |
|---|---|
| `script-injection` | PR 标题、分支名、webhook 内容、构建参数被插值进 shell 步骤 |
| `secret-interpolation` | 密钥被插值进 shell 步骤 |
| `controller-execution` | 在 Jenkins controller 上跑的步骤 |
| `unpinned-library` | 共享库从分支加载，比如 `@Library('lib@main')` |
| `unpinned-image` | 镜像没写 tag，或者用 `latest`（pedantic 下没有 digest 也报） |
| `unrestricted-input` | 谁都能点批准的 `input`（加 `--persona pedantic` 才显示） |

Jenkins 里最常见的写法长这样：

```groovy
sh "npm publish --token ${TOKEN}"
```

双引号让 Groovy 先把 `TOKEN` 拼进脚本，再交给 shell。jenkins-lint 会直接指出来：

```console
high[secret-interpolation]: TOKEN is a secret, and Groovy interpolates it into the sh script: the process arguments show it, and shell metacharacters in it run. Use single quotes, as in sh '... "$TOKEN" ...', so that the shell reads it from the environment.
  --> Jenkinsfile:13:45
   |
13 |                     sh "npm publish --token ${TOKEN}"
   |                                             ^^^^^^^^
```

值经过一个变量再进 shell，它也能跟过去，告诉你是从哪读进来的：

```console
high[script-injection]: CHANGE_BRANCH is the name of the pull request's branch, and Groovy puts it into branch and interpolates that into the sh script: ...
 --> Jenkinsfile:8:38
  |
7 |                     def branch = "${env.CHANGE_BRANCH}"
  |                                   -------------------- CHANGE_BRANCH is read here, into branch
8 |                     sh "git checkout ${branch}"
  |                                      ^^^^^^^^^
```

这跟 Ultralytics 那次是同一类问题，分支名是提 PR 的人自己起的，他想起什么名字就起什么名字。

有些问题可以自动修，学的是 ruff 的做法。`--diff` 先看要改什么，`--fix --unsafe-fixes` 再真改：

```diff
-                    sh "npm publish --token ${TOKEN}"
+                    sh 'npm publish --token "$TOKEN"'
```

这类修复可能改变流水线的行为，所以标成 unsafe，你不开它就不动。

## 语法检查，跟 Jenkins 对过答案

离线检查最怕的是，它说你错了，Jenkins 说你没错。

所以错误信息尽量用 Jenkins 自己的说法。比如 `post` 里把 `always` 写成 `alway`：

```console
error: Invalid condition "alway" - valid conditions are [always, changed, fixed, regression, aborted, success, unsuccessful, unstable, failure, notBuilt, cleanup]
  --> Jenkinsfile:19:9
   |
19 |         alway {
   |         ^
```

准不准，看两组数据：

- Jenkins 自己的校验器有一批测试文件，287 个正确的全部通过，90 个不依赖插件的错误全部抓到。
- 11 月拿 17,373 个公开 Jenkinsfile 跟 Jenkins 逐个对比，没有误报。有 11 个文件它比 Jenkins 严格，是故意的，比如一个文件里写了两个 `pipeline` 块。漏掉了 6 个。[完整结果](https://github.com/jenkinsci/jenkins-lint/tree/main/corpus#results)在仓库里。

速度方面，17,470 个文件、380 万行，单核 13 秒。（Jenkins 这时候大概还在启动）

## 2.2：离线也能查 step 参数

离线检查一直有个短板。step 名字和参数取决于你装了哪些插件，它不知道。

`junit testResultz: '...'` 这种手滑，以前只能等跑起来才发现。

2.2.0 加了两个办法，都不用连 Jenkins：

- `--plugins plugins.txt`：给它你的插件列表。它内置了一份所有插件 step 的目录，来自 Jenkins 官方的 Pipeline Steps Reference，每周更新。
- `--steps jenkins-steps.json`：管理员在 Script Console 里跑一次导出脚本，把你那台 Jenkins 实际有的 step 导出来。

```console
$ jenkins-lint --steps jenkins-steps.json Jenkinsfile
error[invalid-step-parameter]: Invalid parameter "testResultz", did you mean "testResults"?
 --> Jenkinsfile:7:23
  |
7 |                 junit testResultz: 'build/test-results/*.xml'
  |                       ^
```

`--plugins` 用的是每个插件的最新版，你的版本可能对不上，所以它查出来的只算 warning。要准，就用 `--steps`。

还想更准，`--remote` 会把离线通过的文件再发给你自己的 Jenkins 校验一遍。

## 老仓库也能用

一个写了好几年 Pipeline 的仓库，第一次跑可能报几百个问题。（别慌，大家都一样）

不用一次修完。先记一个 baseline：

```bash
jenkins-lint --write-baseline .
git add .jenkins-lint-baseline.json
```

之后只有新问题会让检查失败。语法和结构错误不进 baseline，该修的还得修。

## 在哪都能跑

pre-commit：

```yaml
repos:
  - repo: https://github.com/jenkinsci/jenkins-lint
    rev: v2.2.0
    hooks:
      - id: jenkins-lint
```

GitHub Actions，问题直接标在 PR 的代码行上：

```yaml
- run: pipx run jenkins-lint --output-format github .
```

也可以在 Jenkins 里查 Jenkinsfile，自己查自己：

```groovy
pipeline {
    agent {
        docker { image 'ghcr.io/jenkinsci/jenkins-lint:2' }
    }
    stages {
        stage('Lint') {
            steps {
                sh 'jenkins-lint .'
            }
        }
    }
}
```

`--output-format sarif` 可以接 GitHub code scanning，也可以接 Jenkins 的 Warnings Next Generation 插件。

顺便一提，jenkins-lint 自己仓库的 GitHub Actions，2.2.0 起也用 zizmor 查。（向前辈致敬，也怕被前辈查出问题）

## 还做不到的

离线检查不知道插件提供的 agent 类型和 tools，这部分要靠 `--remote`。

`class` 里面写的 Java 代码，它不细看，对比时漏掉的 6 个错误大多在这里。

安全规则也有误报的可能。觉得哪条判错了，`// jenkins-lint: ignore[rule]` 可以先关掉这一处，也欢迎[提 issue](https://github.com/jenkinsci/jenkins-lint/issues)告诉我。

英文介绍发在了 [jenkins.io 博客](https://www.jenkins.io/blog/2026/11/30/jenkins-lint/)上，文档在 [jenkinsci.github.io/jenkins-lint](https://jenkinsci.github.io/jenkins-lint/)。

先跑一下 `jenkins-lint .` 吧，看看你的 Jenkinsfile 里有几个 high。

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

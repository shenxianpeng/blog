---
title: Jenkins 终于有了自己的 zizmor
summary: |
  Dockerfile 有 hadolint，GitHub Actions 有 zizmor，Jenkinsfile 一直缺一个不用连 Jenkins 就能查语法和安全问题的工具。jenkinsfilelint 到了 2.0 推倒重来，改名 jenkins-lint，用 Rust 重写，默认离线检查。
tags:
  - Jenkins
  - Pipeline
  - Security
  - Open Source
authors:
  - shenxianpeng
date: 2026-12-02
---

提起 zizmor，用 GitHub Actions 的人应该都知道它，对吧？

zizmor 是一个用 Rust 写的静态检查工具，专门查 GitHub Actions 里的安全问题。我觉得它已经是 GitHub Actions 静态检查的事实标准了。所以如果你的 GitHub 仓库还没跑过它，可以挑个心情好的日子试试看。

再举个例子，hadolint。写过 Dockerfile 的人应该都知道。

虽然 Docker 官方后来也出了自己的检查（`docker build --check`），但 hadolint 才是 Dockerfile 静态检查的事实标准。可能是先入为主吧，用户的心智早就被它占了。

对我来说，我很少用 Docker 官方的，基本还是习惯用 hadolint，不换了。

另外，hadolint 是 Haskell 写的，发布出来是一个静态二进制，所以在 CI 里集成不太方便，尤其是 pre-commit。官方只有两条路：要么用 Docker，要么你先自己用 Homebrew 之类的工具把它装好。

这对用户特别不友好，相关的 [issue](https://github.com/hadolint/hadolint/issues/886) 在官方仓库挂了三年。后来我把它打包成了 Python 包，解决了这个问题，也表示过愿意贡献给官方，但到现在官方也没说接收。

不过我的 [hadolint-pre-commit](https://github.com/shenxianpeng/hadolint-pre-commit) 基本已经成了 hadolint 默认的 pre-commit hook，看下载量就知道：[hadolint-py](https://pypi.org/project/hadolint-py/) 上个月下载了 18 万多次。（官方没收，用户先收了）

大家用它，是因为用了以后不用自己操心跟上游的事。上游一发新版本，我这边就跟上。

好，回到 Jenkins。jenkins-lint 其实就相当于：

- hadolint 之于 Dockerfile
- zizmor 之于 GitHub Actions
- jenkins-lint 之于 Jenkinsfile

## 别人家都有，Jenkins 呢

Jenkins 官方其实也提供了检查 Jenkinsfile 的办法，问题在于它每次都要跟 Controller 通信。Controller 上有哪些 step，它去 Controller 上查，你的写法对不上就报错。

这么做是为了在提交代码之前就确认 Jenkinsfile 没问题，而不是提交完一跑 job，咔嚓，失败了。

另外，安全这块更是没人管。比如 Groovy 插值把密钥传给了 `sh`，Jenkins 要等构建跑起来，才在日志里提醒一句不安全。提醒完也就过去了，很少有人回头去改。

安全和最佳实践这块，一直缺一个真正好用的静态检查工具。

## 我之前的做法

2025 年，我给 Jenkins 做了这样一个工具，叫 jenkinsfilelint，当时还写过一篇文章。它是一个 pre-commit hook，把 Jenkinsfile 发给 Jenkins Controller 去校验。后来这个项目进了 Jenkins 官方组织。

但成了正式的 Jenkins 项目以后，我越来越觉得这种方式不够极致，不够优雅。虽然能用，但体验上不够好。

这也不全是 jenkinsfilelint 项目的问题，Jenkins 本身就不带静态的 Jenkinsfile 检查。以前有个 Jenkinsfile Runner 项目，但它已经三年多没发过新版本了。

所以我当时提供了两种方式：

1. 要么用户自己连 Controller，这通常需要 Controller 的 URL、用户名和 token。问题是这些凭据怎么维护？总不能提交到代码库里吧。所以拿来做本地的静态检查，体验还是不够好。
2. 用 Docker 马上起一个 Controller，再去校验。这有两个问题：一是慢，第一次要等 20 到 40 秒；二是你得有 Docker，跟我当年给 hadolint 解决的是同一个问题。

所以说能用，但我一直特别不满意。（自己写的工具自己嫌弃，这种感觉谁懂）

## 2.0：推倒重来

后来我有了一个大胆的想法：既然 Jenkinsfile Runner 项目指望不上了，那就毫无历史包袱地重新开始干！GitHub Actions 有 zizmor，Jenkins 为什么不能有自己的 zizmor？

于是我痛定思痛，在 2.0 里把 1.x 的两种默认做法直接废掉了：不再默认连 Controller，Docker 也去掉了。从 2.0 开始，跟 Docker 再没有关系。

1.x 主要靠连 Controller；2.0 默认是离线的静态检查，连 Controller 变成了可选项（`--remote`）。（或许在 3.0 的时候我连 `--remote` 都废掉，让它成为一个专一的静态检查工具）

另外，1.x 主体是 Python 写的，2.0 直接换成了 Rust。为什么？因为 Rust 在这类静态检查工具上用得非常广，zizmor 就是 Rust 写的，Python 圈的 uv、ruff 也都是 Rust 写的。想把这件事做到 zizmor 那个水平，重写是躲不掉的。如果继续使用 Python 写的 linter 去追 Rust 写的 linter，有点像骑共享单车追地铁。

为了确认它查得准，我扫了 GitHub 上 17,470 个公开的 Jenkinsfile 和共享库文件，其中 17,373 个拿去跟 Jenkins 逐个对过答案，再把静态分析一点点做出来。

现在装起来就两行：

```bash
pip install jenkins-lint
jenkins-lint .
```

不需要 Jenkins，不需要 Docker，也不需要 JVM。

## 它能查什么

在这 17,470 个公开文件里，我用 jenkins-lint 查出来，有 2,105 个带高危问题，1,460 个把密钥直接拼进了 shell 命令，比如最常见的写法长这样：

```groovy
sh "npm publish --token ${TOKEN}"
```

双引号让 Groovy 先把密钥拼进脚本，构建跑起来，它就躺在进程参数里。jenkins-lint 会直接指出来，还可以通过 `--fix --unsafe-fixes` 帮你直接修复，让 shell 从环境变量里读。

其他能做的，简单罗列一下：

- **语法和 Declarative 结构**：报错尽量用 Jenkins 自己的说法。
- **安全问题**：分支名、PR 标题注入，密钥插值，在 Controller 上执行，共享库和镜像没锁版本，谁都能批准的 `input`，一共 6 条规则。
- **step 参数**：2.2 起，给它你的 `plugins.txt`，或者从 Jenkins 导出的 step 列表，离线也能查 `junit testResultz:` 这种手滑错误。
- **老仓库**：第一次跑报几百个也别慌，`--write-baseline` 记下现有问题，之后只拦新的。
- **在哪都能跑**：pre-commit、GitHub Actions、Jenkins 里都行。

速度方面也没得说，17,470 个文件、380 万行，单核 13 秒。

## 为什么是我来做

我跟 Jenkins 的缘分，得从 2011 年算起。那时候我在京东，第一次用它，用法很简单，就是 Freestyle 那种点点鼠标配出来的 job。而且那会儿它还不叫 Jenkins，叫 Hudson，后来才改的名。很多人可能都不知道它还有这么个前身。

之后这些年，我一直在用 Jenkins，从 Freestyle 一路用到 Pipeline。

中间我还差点写了一本 Jenkins 的书。当时国内讲 Jenkins 的书不多，也就一两本，我很想写，连清华大学出版社的合同都签了。后来实在太忙，算了一下，写完得花半年到一年，最后只好单方面跟出版社说，因为个人原因不写了。（合同都签了又跑路，现在想想还有点不好意思）

书没写成，Jenkins 倒是一直没断过。

再说 linter。2022 年左右，我建了 cpp-linter 这个组织。我觉得它现在是 C/C++ 项目里做 lint workflow 最好用的，有数以千计的开源项目在用，还有更多私有仓库里查不到的。cpp-linter 算是我做 linter 最早埋下的伏笔。

后来做 DevOps 接触了 hadolint，做开源接触了 zizmor，做 Python 项目接触了 uv，然后是 Rust。从 Jenkins 到开源、到 linter、再到 Rust，这条路我几乎都走过一遍。

2025 年那会儿，我其实已经写了半个 Jenkins linter，就是前面说的 jenkinsfilelint：Python 写的，靠现成的基础设施，还得连 Jenkins 服务器。

2026 年不一样了。AI 模型的能力大幅提升，Rust 在这类工具上又有天然优势，我可以很大胆地去想，再把它做出来。种种原因加在一起，我觉得我就是最适合干这件事的人。

然后上个月，我就把它干了。

接下来，我会以 Jenkins 老用户、开源作者、cpp-linter 作者这几重身份，继续把 jenkins-lint 做好。我希望它最后就像我在推特上发的那样：

> hadolint for Dockerfiles, zizmor for GitHub Actions, and now jenkins-lint for Jenkinsfiles.

## 最后

英文介绍发在了 [jenkins.io 博客](https://www.jenkins.io/blog/2026/11/30/jenkins-lint/)上，所有规则和参数在[文档](https://jenkinsci.github.io/jenkins-lint/)里。查错了或者漏了，欢迎[提 issue](https://github.com/jenkinsci/jenkins-lint/issues)。

先跑一下 `jenkins-lint .` 吧，看看你的 Jenkinsfile 里有几个 high。

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

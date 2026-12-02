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

![jenkins-lint 检查一个目录：报出语法错误和安全问题](demo.gif)

提起 zizmor，用过 GitHub Actions 的人应该都知道它，是吧？

zizmor 是一个用 Rust 写的静态检查工具，专门查 GitHub Actions 里的安全问题。它已经是 GitHub Actions 安全检查的事实标准了。所以如果你的 GitHub 仓库还没跑过它，可以挑个心情好的日子试试看。

再举个例子，hadolint。写过 Dockerfile 的人应该都知道。它几乎也是 Dockerfile 静态检查的事实标准。虽然 Docker 官方后来也出了自己的检查（`docker build --check`），但可能是先入为主吧，用户的心智早就被 hadolint 占了。

对我来说，我很少用 Docker 官方的，因为 hadolint 早已深入到我很多有 Dockerfile 的仓库里了，懒得换了，再说我也不是很喜欢官方在 Dockerfile 里忽略问题的方式：只能在文件开头整份跳过，没法像 hadolint 那样按行忽略，比如这样：

```dockerfile
# check=skip=JSONArgsRecommended,StageNameCasing
```

另外，hadolint 是 Haskell 写的，发布出来是一个静态二进制，所以在 pre-commit 里用起来不太方便。官方只有两条路：要么用 Docker，要么你先自己把它装好。

这对用户来说特别不友好，相关的 [issue](https://github.com/hadolint/hadolint/issues/886) 在官方仓库挂了三年。后来我把它打包成了 Python 包，解决了这个问题，也表示过愿意贡献给官方，但到现在官方也没说接收。

不过我的这个 [hadolint-pre-commit](https://github.com/shenxianpeng/hadolint-pre-commit) 已经是很多人在 pre-commit 里用 hadolint 的首选，看下载量就知道：[hadolint-py](https://pypi.org/project/hadolint-py/) 上个月下载了 18 万多次。（官方没收，用户先收了）

大家用它，就不用再自己管理二进制文件了。上游一发新版本，我这边就跟上，用户只需要锁定一个版本就好。

那 Jenkinsfile 呢？以前还真没有这样一个工具。现在有了，就是 jenkins-lint。它们三个的关系就是：

- hadolint 之于 Dockerfile
- zizmor 之于 GitHub Actions
- jenkins-lint 之于 Jenkinsfile

## 为什么是我来做

沈工跟 Jenkins 的缘分，得从 2011 年算起。那时候我第一次用它，用法很简单，就是 Freestyle 那种点点鼠标配出来的 job。而且那会儿它还不叫 Jenkins，叫 Hudson，后来才改的名。可能有些年轻的小老弟还不知道它的前身。

之后这些年，我一直在用 Jenkins，从 Freestyle 一路用到 Pipeline，再到 Shared Library。

中间我还差点写了一本 Jenkins 的书。当时国内讲 Jenkins 的书不多，也就一两本，我很想写，连出版社的合同都签了。后来实在太忙，考虑了一下，写完得花半年到一年，还是眼前的工作要紧，最后只好单方面跟出版社说，因为个人原因不写了。（合同都签了又跑路，现在想想挺遗憾，但就是没办法，鱼和熊掌不可兼得）

书没写成，Jenkins 倒是一直没断过。

再说 linter。我从 2022 年左右开始做 cpp-linter，到现在可以说它是 C/C++ 项目里做 lint workflow 最好用的，有数以千计的开源项目在用，还有更多私有仓库里查不到的。cpp-linter 算是我做 linter 最早埋下的伏笔。

![cpp-linter 在 C/C++ 领域的排名](cpp-linter-ranking.png)

做 DevOps 接触了 hadolint，做开源接触了 zizmor，做 Python 项目接触了 uv 和 ruff，以及 Rust。从 Jenkins 到开源、到 linter、再到 Rust，这几样都算是我的老熟人了。

2025 年那会儿，我其实已经写了半个 Jenkins linter，就是它的前身 jenkinsfilelint：Python 写的，靠现有的基础设施做出来的。

2026 年不一样了。AI 模型的能力大幅提升，Rust 在工具领域又有天然的性能优势，我可以很大胆地去想：不依赖 JVM，也不依赖已经停更的 Jenkinsfile Runner 项目，自己从 0 开始，没有历史包袱地打造 Jenkins 自己的 zizmor。种种原因加在一起，我就把这件事干了，正式发布了 jenkins-lint 2.0。

对了，我还给 jenkins-lint 做了一个 artwork，已经收进了 Jenkins 官网的 [artwork 页面](https://www.jenkins.io/artwork/#jenkins-lint)。lint 在英文里本来就有衣服上的绒毛的意思，所以 Jenkins 管家手里拿的是一个粘毛滚筒。

![jenkins-lint 的 artwork：Jenkins 管家拿着粘毛滚筒](jenkins-lint-artwork.png)

那么 jenkins-lint 2.0 到底能干什么？

基本就是 Jenkinsfile 的静态检查，也包括安全检查。安全这块以前更没人在提交前查，比如 Groovy 插值把密钥传给了 `sh`，Jenkins 要等构建跑起来，才在日志里提醒一句不安全。提醒完也就过去了，很少有人回头去改。

## 2.0 推倒重来

我在 2.0 里把 1.x 的两种默认做法（要么连你自己的 Controller，要么用 Docker 临时起一个）直接废掉了：不再默认连 Controller，Docker 支持也去掉了。从 2.0 开始，检查再也不需要 Docker，也彻底放下了对 Jenkinsfile Runner 项目的念想。

2.0 默认是离线的静态检查，连 Controller 变成了可选项（`--remote`）。（或许在 3.0 的时候我连 `--remote` 都废掉，让它成为一个专一的静态检查工具）

另外，1.x 主体是 Python 写的，2.0 直接换成了 Rust。前面也说了，Rust 在这类静态检查工具上用得非常广，zizmor 就是 Rust 写的，uv、ruff、ty 也都是 Rust 写的。

想把这件事做到 zizmor 那个水平，用 Rust 重写是躲不掉的。

说了这么多，怎么使用呢？

非常简单，在任何有 Jenkinsfile 或其他 Pipeline 文件的项目下直接执行：

```bash
uvx jenkins-lint .
```

你就能看到你的 Pipeline 有没有语法错误和安全问题。

## 它能查什么

它能做的，简单罗列一下：

- **语法和 Declarative 结构**：报错尽量用 Jenkins 自己的说法。
- **安全问题**：分支名、PR 标题注入，密钥插值，在 Controller 上执行，共享库和镜像没锁版本，谁都能批准的 `input`，一共 6 条规则。
- **step 参数**：2.2 起，给它你的 `plugins.txt`，或者从 Jenkins 导出的 step 列表，离线也能查 `junit testResultz:` 这种手滑错误。
- **老仓库**：第一次跑报几百个也别慌，`--write-baseline` 记下现有问题，之后只拦新的。
- **在哪都能跑**：pre-commit、GitHub Actions（PR 行内标注、code scanning）、Jenkins 里都行，还有 Docker 镜像和静态二进制。
- **顺藤摸瓜**：密钥和 PR 里的输入会顺着变量一路追到执行它的 `sh`，报错直接指回这个值是从哪来的。
- **自动修复**：参考了 ruff，每个修复都标明安全还是不安全，`--fix` 只做安全的，`--unsafe-fixes` 才动可能改变行为的。

速度方面也没得说。以前通过 Jenkins Controller 验证，每个文件都要走一次网络请求，用 Docker 临时起一个 Controller，第一次还得等 20 到 40 秒，现在跑 17,470 个文件、380 万行，单核只要 13 秒。

## 最后

英文介绍发在了 [jenkins.io 博客](https://www.jenkins.io/blog/2026/11/30/jenkins-lint/)上，所有规则和参数在[文档](https://jenkinsci.github.io/jenkins-lint/)里。查错了或者漏了，欢迎[提 issue](https://github.com/jenkinsci/jenkins-lint/issues)。

接下来，我会以 Jenkins 老用户、开源作者、cpp-linter 作者这几重身份，继续把 jenkins-lint 做好。我希望它最后就像我在推特上发的那样：

> hadolint for Dockerfiles, zizmor for GitHub Actions, and now jenkins-lint for Jenkinsfiles.

先跑一下 `jenkins-lint .` 吧，看看你的 Jenkinsfile 里有几个 high。

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

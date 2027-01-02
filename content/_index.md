---
title: "把软件稳稳发出去。"
heroTitle: "把软件<br>稳稳发出去。"
heroRole: "构建与发布工程师，2009 年入行 · 欧洲"
heroLead: "我做的开源工具，在 commit 到 release 之间帮你把关。代码是人写的还是 AI 写的，都一样检查。"
heroButtons:
  - label: "看项目"
    url: "/zh-cn/portfolio/"
  - label: "读文章"
    url: "/zh-cn/posts/"
    style: "outline"
heroAlso:
  label: "从 commit 到 release"
  stages:
    - stage: "commit"
      note: "用一份配置检查提交信息、分支名和 AI 署名"
      links:
        - label: "commit-check"
          url: "https://commit-check.com/"
        - label: "Conventional Branch"
          url: "https://conventionalbranch.org/"
    - stage: "review"
      note: "在每个 PR 上跑 clang-format 和 clang-tidy"
      links:
        - label: "cpp-linter"
          url: "https://cpp-linter.github.io/"
          tag: "主打"
    - stage: "build"
      note: "离线检查 Jenkinsfile；用 AI 解释构建为什么失败"
      links:
        - label: "jenkins-lint"
          url: "https://github.com/jenkinsci/jenkins-lint"
        - label: "explain-error"
          url: "https://github.com/jenkinsci/explain-error-plugin"
    - stage: "release"
      note: "每个 LLVM 版本都有静态的 clang-format 和 clang-tidy"
      links:
        - label: "clang-tools-static-binaries"
          url: "https://github.com/cpp-linter/clang-tools-static-binaries"
proof:
  stats:
    - value: "50 万+"
      label: "clang-tools 静态二进制累计下载"
    - value: "1000+"
      label: "个 GitHub 仓库在用 cpp-linter"
    - value: "9 万+"
      label: "commit-check 每月的 PyPI 下载量"
    - value: "Jenkins 组织"
      label: "成员，在 jenkinsci 下维护两个项目"
  usersLabel: "这些公司和组织的项目在用 cpp-linter"
  users: ["AWS", "Apache", "Samsung", "Qualcomm", "Bloomberg", "LLNL", "Nextcloud"]
flagship:
  label: "cpp-linter"
  title: "每个 PR 都自动检查"
  text: "在每个 PR 上跑 clang-format 和 clang-tidy，有 GitHub Action、pre-commit hook 和 Python 包三种用法。修改建议直接出现在 PR 的 review 里，点一下 Commit suggestion 就能提交。"
  chips: ["thread comment", "PR review suggestions", "step summary", "auto-fix"]
  chipActive: "PR review suggestions"
  links:
    - label: "文档"
      url: "https://cpp-linter.github.io/"
    - label: "GitHub"
      url: "https://github.com/cpp-linter"
  demo: "cpp-linter-review"
  demoLabel: "cpp-linter 在 GitHub PR 上的效果：github-actions 对 src/demo.hpp 给出一条 clang-format 修改建议，把构造函数的初始化列表拆成多行，下面是 Commit suggestion 按钮，cpp-linter 检查通过。"
features:
  - label: "commit-check"
    title: "提交规范，写进一份配置文件"
    text: "提交信息、分支名、作者、sign-off、tag、文件和 AI 署名，都用一份配置文件来检查。可以跑在 CI 里、pre-commit 里，也可以让 AI agent 读它的 JSON 输出。"
    chips: ["GitHub Action", "pre-commit hook", "--format json", "AI 署名"]
    chipActive: "--format json"
    links:
      - label: "commit-check.com"
        url: "https://commit-check.com/"
      - label: "GitHub"
        url: "https://github.com/commit-check/commit-check"
    demo: "commit-check"
    demoLabel: "终端演示：把提交信息 “Fix: add streaming support” 交给 commit-check，并加上 --format json。输出的 checks 数组里失败的那一项，规则是 CC001，状态是 fail，建议改用 “fix: add streaming support”。"
    flip: true
  - label: "jenkins-lint"
    title: "不用连 Jenkins，就能检查 Jenkinsfile"
    text: "Dockerfile 有 hadolint，GitHub Actions 有 zizmor，Jenkinsfile 现在有 jenkins-lint。不需要 Jenkins controller，在本地就能查语法、Declarative Pipeline 结构和安全问题。比如把 PR 标题直接拼进 sh，提交之前就能拦下来。Rust 写的一个二进制，是 Jenkins 官方组织 jenkinsci 下的项目。"
    chips: ["语法", "Declarative Pipeline", "安全检查", "--fix"]
    chipActive: "安全检查"
    links:
      - label: "文档"
        url: "https://jenkinsci.github.io/jenkins-lint/"
      - label: "GitHub"
        url: "https://github.com/jenkinsci/jenkins-lint"
    demo: "jenkins-lint"
    demoLabel: "终端演示：在仓库里运行 jenkins-lint，它报出一条 high 级别的 script-injection：Jenkinsfile 第 6 行的 sh 用 Groovy 插值拼进了 CHANGE_TITLE，也就是 PR 标题。最后一行是 1 finding (1 high)。"
products:
  title: "产品"
  text: "一个让只有 Java 8 的构建机继续连新版 Jenkins，一个把 Mac 备份到你自己的硬盘、S3 桶或者 NAS。"
  also: "另外还有 [keelapps](https://keelapps.app)：给 Jira 和 Confluence Cloud 管理员用的几个应用，已经在 Atlassian Marketplace 上架。"
  items:
    - name: "keelinfra"
      label: "免费 · 开源 · 提供付费支持"
      text: "有了 Agent8，AIX、Solaris、HP-UX 这些构建机还能像普通节点一样连上新版 Jenkins。"
      url: "https://keelinfra.io/jenkins/"
      preview: "agent8"
      style: "card"
      tone: "dark"
    - name: "Keelhaven"
      label: "免费 · 开源 · macOS 14+"
      text: "把 Mac 备份到你自己的硬盘、S3 桶或者 NAS。基于 restic 的菜单栏应用，加密在本机完成。"
      url: "https://keelhaven.app"
      preview: "keelhaven"
      style: "card"
  moreLabel: "了解更多"
writing:
  title: "文章"
  text: "从 2017 年写到现在，中文、英文都有。"
sponsor:
  text: "如果这些工具帮你省了时间，欢迎赞助，我好继续维护下去。"
  label: "在 GitHub 上赞助"
  url: "https://github.com/sponsors/shenxianpeng"
---

## 关注公众号

中文文章也会发在微信公众号「沈显鹏」，扫码就能关注。

{{< figure src="img/qrcode.jpg" alt="微信公众号「沈显鹏」二维码" class="mx-auto home-qrcode" nozoom="true" >}}

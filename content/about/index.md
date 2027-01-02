---
title: "关于"
date: 2022-06-13T20:55:37+01:00
# The day the text last changed in substance (AGENTS.md, "Front Matter").
lastmod: 2027-01-01
draft: false

showDate : false
showDateOnlyInArticle : false
showDateUpdated : false
showHeadingAnchors : false
showPagination : false
showRelatedContent : false
showReadingTime : false
showTableOfContents : false
showTaxonomies : false
showWordCount : false
showSummary : false
sharingLinks : false
showEdit: false
showViews: false
showLikes: false
showAuthor: true
layoutBackgroundHeaderSpace: false

# 分享图：全站通用的卡片（头像和名字），在 X 上以大图显示。
images: ["img/social-card.png"]

# 页首和正文旁的事实栏（layouts/about/single.html）。
role: "构建与发布工程师，2009 年入行 · 欧洲"
links:
  - label: "GitHub"
    url: "https://github.com/shenxianpeng"
    primary: true
  - label: "X"
    url: "https://x.com/xianpengshen"
  - label: "公众号"
    url: "/zh-cn/#关注公众号"
  - label: "邮件"
    url: "mailto:xianpeng.shen@gmail.com"
facts:
  label: "速览"
  items:
    - label: "入行"
      value: "2009 年"
    - label: "维护"
      value: "cpp-linter、commit-check"
    - label: "在用 cpp-linter"
      value: "1000 多个仓库"
    - label: "Jenkins"
      value: "组织成员，2 个项目"
    - label: "写博客"
      value: "2017 年起"
    - label: "语言"
      value: "中文、英文"
---

DevOps 与发布工程师。我做开源工具，帮团队把软件稳稳发出去，上游不管了也一样。

我 2009 年入行，一直在做构建、测试和发布。现在用 AI 写代码很快，但代码写完以后的事一点没少：提交要检查，老机器上要能构建，发出去的版本要说得清是怎么来的，过几年出了漏洞还得有人修。下面这些项目就是做这些事的。另外，从 2027 年 12 月起，欧盟的《网络弹性法案》（CRA）会要求在欧盟卖软件的厂商必须做到其中一部分。

## 从提交到发布，再到发布之后

{{< pipeline >}}

- **commit**　[commit-check](https://github.com/commit-check/commit-check)：用一份配置检查提交信息、分支名和 AI 署名，CI 里和 pre-commit 里都能跑。有 200 多个仓库在用，每月下载 9 万多次。[Conventional Branch](https://conventionalbranch.org)：一套分支命名规范。
- **review**　[cpp-linter](https://github.com/cpp-linter)：在每个 PR 上跑 clang-format 和 clang-tidy。GitHub 上有 1000 多个仓库在用，其中有 AWS、Apache、Samsung、Qualcomm、Bloomberg 的项目。
- **build**　[jenkins-lint](https://github.com/jenkinsci/jenkins-lint)，Jenkins 官方组织下的项目：不需要 Jenkins 服务器，离线就能检查 Jenkinsfile 和共享库里的语法错误和安全问题。[explain-error-plugin](https://github.com/jenkinsci/explain-error-plugin) 也在 Jenkins 组织下，用 AI 解释构建为什么失败。[Agent8](https://github.com/keelinfra/agent8) 让只有 Java 8 的构建机（AIX、Solaris、HP-UX）还能连上新版 Jenkins。
- **release**　clang-format、clang-tidy 的[静态二进制](https://github.com/cpp-linter/clang-tools-static-binaries)，每个 LLVM 版本我都会发一份，累计下载超过 50 万次。[release-ledger](https://github.com/keelinfra/release-ledger) 在你发 release 的时候自动附上 SBOM 和签名的 provenance。
- **support**　[Extended Security for Jenkins 2.541.x](https://github.com/keelinfra/jenkins-extended-security)：Jenkins 2.541.3 是最后一个能跑在 Java 17 上的 LTS，这个项目把之后发布的核心安全修复补回去。[MkDocs NG](https://mkdocs-ng.org)：长期维护的 MkDocs 1.x，原来的站点和插件不用改，照样能构建。

## 产品

这两个产品都是给公司里维护研发工具的团队用的。

- [keelinfra](https://keelinfra.io)：给暂时跟不上上游版本的 CI 用。Agent8、Extended Security for Jenkins 这些都免费开源，测试过程也公开，需要有人兜底的话可以买支持。
- [keelapps](https://keelapps.app)：给 Jira 和 Confluence Cloud 管理员用的工具。

业余时间还做了 [Keelhaven](https://keelhaven.app)，一个免费的 Mac 备份应用，把数据备份到你自己的硬盘、S3 桶或者 NAS。

详细介绍在[作品](/zh-cn/portfolio/)页。

## 一直在做的事

{{< progress >}}

## 社区

我是 Jenkins GitHub 组织的成员。博客从 2017 年写到现在，中文文章也会发在公众号「沈显鹏」。

## 常见问题

经常有人问的几个问题，每条后面都附了出处。

{{< faq >}}

## 支持我

博客一直没有广告。如果文章或工具帮到了你，可以在 [GitHub Sponsors](https://github.com/sponsors/shenxianpeng) 赞助，也可以通过 [Thanks.dev](https://thanks.dev/u/gh/shenxianpeng) 支持，或者[请我喝杯咖啡](https://buymeacoffee.com/shenxianpeng)。

## 联系我

工具用起来有问题，或者想聊聊，可以发邮件到 [xianpeng.shen@gmail.com](mailto:xianpeng.shen@gmail.com)，也可以在 [GitHub](https://github.com/shenxianpeng)、[X](https://x.com/xianpengshen) 上找我。

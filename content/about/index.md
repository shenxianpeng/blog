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
    - label: "在这里写作"
      value: "2017 年起"
    - label: "语言"
      value: "中文、English"
---

DevOps 与发布工程师。我做开源工具，帮团队把软件稳稳发出去，上游不管了也一样。

2009 年入行，我一直在做构建、测试和发布。AI 让写代码变便宜了，代码写完之后的事一样没便宜：这次改动是谁、或者哪个 agent 提交的，在你手上那些机器上还能不能构建，发出去的版本说不说得清来历，往后几年出了漏洞谁来补。下面这些项目做的就是这一段。从 2027 年 12 月起，对在欧盟卖软件的厂商来说，其中一部分还是欧盟《网络弹性法案》规定的法律义务。

## 从提交到发布，再到发布之后

{{< pipeline >}}

- **commit**　[commit-check](https://github.com/commit-check/commit-check)：一份策略统一校验提交信息、分支名和 AI 署名，CI 里或 pre-commit 里都能跑。有 200 多个仓库在用，每月下载 9 万多次。[Conventional Branch](https://conventionalbranch.org)：分支命名规范。
- **review**　[cpp-linter](https://github.com/cpp-linter)：每个 PR 上跑 clang-format 和 clang-tidy。GitHub 上有 1000 多个仓库依赖它，包括 AWS、Apache、Samsung、Qualcomm、Bloomberg 的项目。
- **build**　[jenkins-lint](https://github.com/jenkinsci/jenkins-lint)，Jenkins 官方组织下的项目：离线检查 Jenkinsfile 和共享库里的语法错误和安全问题，不需要 Jenkins 服务器。[explain-error-plugin](https://github.com/jenkinsci/explain-error-plugin) 也在 Jenkins 组织下，用 AI 解释构建为什么失败。[Agent8](https://github.com/keelinfra/agent8) 让只有 Java 8 的构建机（AIX、Solaris、HP-UX）继续接入新版 Jenkins。
- **release**　我给每个 LLVM 版本发布的 clang-format、clang-tidy [静态二进制](https://github.com/cpp-linter/clang-tools-static-binaries)，累计下载超过 50 万次。[release-ledger](https://github.com/keelinfra/release-ledger) 在你发布 release 时附上 SBOM 和签名的构建溯源。
- **support**　[Extended Security for Jenkins 2.541.x](https://github.com/keelinfra/jenkins-extended-security)：Jenkins 2.541.3 是最后一个能跑在 Java 17 上的 LTS，这个项目把之后发布的核心安全修复补回去。[MkDocs NG](https://mkdocs-ng.org)：长期维护的 MkDocs 1.x，已有站点和插件照常构建。

## 产品

两个产品面向同一群人：在公司里维护研发工具的团队。

- [keelinfra](https://keelinfra.io)：给暂时跟不上上游的 CI 用。Agent8、Extended Security for Jenkins 等都免费开源，测试过程公开，需要有人兜底时可以买支持。
- [keelapps](https://keelapps.app)：Jira 与 Confluence Cloud 的管理工具。

业余还做了 [Keelhaven](https://keelhaven.app)，一个免费的 Mac 备份应用，把数据备份到你自己的存储。

每一个的细节都在[作品](/zh-cn/portfolio/)页。

## 一直在做的事

{{< progress >}}

这个月具体在忙什么，写在[近况](/zh-cn/now/)里。

## 社区

Jenkins GitHub 组织成员。博客从 2017 年写到现在，中文版同步发在公众号「沈显鹏」。

## 问我

常被问到的几个问题，每条后面附了出处。

{{< faq >}}

## 支持我

博客一直没有广告。文章或工具帮到了你的话，可以在 [GitHub Sponsors](https://github.com/sponsors/shenxianpeng) 赞助，通过 [Thanks.dev](https://thanks.dev/u/gh/shenxianpeng) 支持，或[请我喝杯咖啡](https://buymeacoffee.com/shenxianpeng)。

## 联系我

工具用起来有问题，或者想聊聊：[xianpeng.shen@gmail.com](mailto:xianpeng.shen@gmail.com)，或在 [GitHub](https://github.com/shenxianpeng)、[X](https://x.com/xianpengshen) 上找我。

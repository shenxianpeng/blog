---
title: "近况"
summary: |
  沈显鹏这个月业余时间在做什么：cpp-linter、commit-check、Jenkins 相关项目和写作。大约每月更新一次。
date: 2027-01-01
# 每次更新这一页，两个语言文件的 lastmod 一起改（AGENTS.md，“Now page”）。
lastmod: 2027-01-01
---

这一页写我这个月业余时间在做什么，大约每月更新一次。做了很多年、还在继续的事在[关于](/zh-cn/about/)页。

## 2027 年 1 月

- **cpp-linter**：12 月和 Brendan 一起发布了 [cpp-linter 2.0 和 cpp-linter-action v3](/zh-cn/posts/2026/cpp-linter-2-0/)，之后十天又出了四个小版本，到 [v3.1.0](https://github.com/cpp-linter/cpp-linter-action/releases)。接下来先处理大家升级到 v3 后报上来的问题。
- **commit-check**：12 月连着发了几个版本，到 [v2.30.0](https://github.com/commit-check/commit-check/releases)。新加了 PR 改动量的上限（CC504 限文件数，CC505 限行数），可以指定哪些 AI 工具能署名提交，Bitbucket 和 Azure DevOps 生成的合并提交也能通过了。
- **Jenkins**：[jenkins-lint](https://github.com/jenkinsci/jenkins-lint/releases) 12 月 31 日发到 v2.7.0，能拿 `plugins.txt` 里固定的插件版本去对安全公告，也会报出健康分低的插件。[explain-error-plugin](https://github.com/jenkinsci/explain-error-plugin/releases) 加了一个不用配置 AI 服务的功能，把失败的构建整理好，复制给 coding agent。
- **写作**：12 月 31 日写完了 [2026 年终回顾](/zh-cn/misc/2026-summary/)。
- **还没想明白的**：AI 提的 PR 要怎么验证、怎么 review，才能放心合并。年终回顾里写过这个问题，到现在也没有答案。
- **今年最想做好的**：把身体照顾好。

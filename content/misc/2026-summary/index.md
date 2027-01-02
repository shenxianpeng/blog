---
title: 2026 年终回顾：在 AI 浪潮里收束精力，做点真正有用的东西
summary: |
  回顾 2026 年：AI 工具从反复切换到固定用 Claude Code，业余项目有放弃的 Open Delivery Spec，也有跑通的 jenkins-lint 和 cpp-linter 2.0。最大的感触是精力不能铺得太散，以及面向 2027 年，把身体照顾好比什么都重要。
tags:
  - Thoughts
  - Summary
  - AI
authors:
  - shenxianpeng
date: 2026-12-31
---

今天是 2026 年 12 月 31 日，距离 2027 年只剩最后一天。趁着年底，简单梳理一下这一年在职业生涯和 AI 方面记得清的几个节点，也算给自己的 2026 留个档。

## 从 AI 工具谈起

上半年我折腾过不少 AI 工具，Copilot、Claude Code、Codex 都用过，中间也用了一段时间 Pi + DeepSeek。直到 6、7 月份左右，我才基本固定在了 Claude Code 上。

契机非常简单：我申请到了 Anthropic 的[开源计划 Claude for Open Source](/zh-cn/posts/2026/claude-for-open-source/)，官方送了半年的 Ultra 订阅（当时还叫 Max 20x，官方价每月 200 美元）。既然工具趁手，额度足够用，下半年也就没再反复切换，安安心心把它当成了主力开发环境。

## 业余项目：有取有舍

借着 AI 的助力，这一年做东西的效率确实比以前翻了不少倍，业余时间也陆陆续续做了很多项目。回顾下来，有失败放弃的，也有跑通落地的。

### 没做成的：Open Delivery Spec

[这个方向](/zh-cn/posts/2026/open-delivery-spec/)的 idea 本身很好，但真要落地并不容易。到目前为止，我依然在琢磨一个问题：AI 提出来的 PR，到底该怎么去验证、怎么 review 才能放心通过？是继续依赖另一套 AI code review 的机制，还是需要像传统 CI 那样，建一个物理隔离的运行环境来兜底？这个课题我还在想，暂时没有标准答案。

![Open Delivery Spec 在 PR 下自动生成的 AI 代码质量报告](open-delivery-spec-report.png)

### 跑通的几个项目

**[jenkins-lint](/zh-cn/posts/2026/jenkins-lint/)（原来叫 jenkinsfilelint）**

这个项目是 2025 年底开始写的，今年 6 月[捐给了 Jenkins 官方](/zh-cn/posts/2026/jenkinsfilelint/)。最早的想法很简单，就是做一个 pre-commit 工具，调用 Jenkins 现有的 API 去验证 pipeline。直到今年 10、11 月份我才突然想明白：我不应该把它做成传统的 Jenkins 插件，而应该做成像 Ruff、zizmor 那样轻快、独立的工具，作为 Agent 时代的基础设施。

放在以前这完全不现实——哪有精力为了静态检查去重新搭一个解析器来分析 Jenkins pipeline，只能依赖 Jenkins runtime。但在 AI 时代这成了可能。我把公开的 Jenkinsfile 抓下来，批量跑规则验证，发现问题再逐一修复。现在这个工具已经非常稳定好用了，算是我今年用 Claude Code 做出来的比较满意的东西。

![jenkins-lint 在终端里离线检查 Jenkinsfile，报出脚本注入等问题](jenkins-lint.png)

**[cpp-linter](/zh-cn/posts/2026/cpp-linter-hooks/)**

在 AI 的推动下，cpp-linter 今年终于发布了用 Rust 重写的 2.0 版本——这个想法其实从 2023 年就开始酝酿并实施了——配套的 cpp-linter-action 也同步更新到了 v3。（感兴趣的话可以直接看[这一篇](/zh-cn/posts/2026/cpp-linter-2-0/)，英文原文在[官方博客](https://cpp-linter.github.io/blog/2026/12/21/cpp-linter-2-0/)）有了 AI 助力，开发速度确实快了不少，目前 cpp-linter 和 commit-check 的发展都挺平稳。

![cpp-linter 时间线：2021 年 8 月 issue #3，2021 年 10 月 Action 跑在 Python 核心上，2022 年 4 月成立 cpp-linter 组织，2023 年 12 月开始用 Rust 重写，2026 年 12 月发布 cpp-linter 2.0 和 cpp-linter-action v3](cpp-linter-timeline.png)

**其他个人项目**

像 [Conventional Branch](/zh-cn/posts/2026/conventional-branch-v1-1-0/) 这样的项目，本身是一份规范，不需要大动干戈，基本处在日常维护状态。GitHub 上的其他项目也都在正常更新。

## 关于精力的反思

这一年给我最大的感触是：AI 确实能帮我们做很多事，但想把一件事做好，精力绝不能铺得太散。

有时候手头闲着，或者觉得订阅的 token 不用就浪费了，写点小玩具、做点实验无可厚非；但核心精力千万不能四面出击，否则最后哪个都做不深。

**把要做的事情想清楚，往往比正在做什么更重要。** 一旦确认了方向和价值，开工就没有回头箭，一门心思扎进去，项目才更有可能做出来；当然，过程中也要时不时抬头看路，根据情况微调方向。

## 面向 2027

2027 年，AI 的演进速度只会更快。作为普通从业者，心里难免会有一种朝不保夕、像在打“临时工”的焦虑感。

能做的其实也就几件事。首先是做好手头的事，保持独立思考，顺其自然；其次是如果条件允许，适度配置一些美股或相关资产。我依然相信 AI 是 2027 年及未来很长一段时间内的时代红利，有点像上一辈人赶上的房产红利。我们或许会因为 AI 失去原有的工作，但绝不能因为 AI 放弃投资，这可能是普通人为数不多能参与其中的机会之一。

不过说到底，未来会怎么样、2027 年我们是不是还有工作、生活会产生什么变化，这些其实都没法完全判断。我们唯一有把握、真正能控制的，就是自己的健康——也就是活得久。

只有活得久，才能在这轮科技浪潮里拿到更多回馈。最近听到一位知名医生说的一句话，我很认同，大意是：

> 未来如果你能多活 10 年，未来还会再送你 10 年。

随着科技和 AI 的持续进步，今天看起来无解的很多问题和疾病，未来也许就会被逐一攻克。把身体照顾好，让自己稳稳地留在牌桌上，比什么都重要。

（以上纯属个人记录，不构成投资建议。新的一年，希望大家都能照顾好自己，多想想未来的走向，规划好工作与生活。）

## 每年回答的四个问题

（2027 年 1 月 2 日补充）

2021 年我没写年终总结，第二年再想补，那一年已经记不太清了。所以从这一篇开始，每年的年终回顾我都回答同样的四个问题，第二年再回头看看变了什么。

**1. 今年主力用的 AI 工具是什么，花了多少钱？**

上半年 Copilot、Claude Code、Codex 轮着用，下半年固定在 Claude Code，订阅是 Claude for Open Source 送的半年，官方价每月 200 美元。

**2. 有多少仓库在用我的开源项目？**

GitHub 上有 1,097 个仓库依赖 [cpp-linter-action](https://github.com/cpp-linter/cpp-linter-action/network/dependents)，至少 931 个仓库在自己的文件里引用了 [Conventional Branch](https://conventionalbranch.org/) 这份规范。这两个数 GitHub 不留历史，过后查不回来，所以每年记一次。

**3. “1000 天后的自己”走到哪了？**

[去年年底](/zh-cn/misc/2025-summary/)我给 1000 天后的自己定了个目标：开发出属于自己的“第二条腿”，工作和生活更加灵活自由。1000 天到 2028 年 9 月 26 日，现在过去了 365 天。

**4. 去年的哪个判断，现在看对了还是错了？**

今年是第一年，没有去年的可以对。先记下一个留给明年：11 月底我写了[《我新开的项目，已经不写 AGENTS.md 了》](/zh-cn/posts/2026/no-more-agents-md/)，觉得 Skill 和 AGENTS.md 的作用会越来越小。明年这个时候回来看，我自己的新项目还写不写。

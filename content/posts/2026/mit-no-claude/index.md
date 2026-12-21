---
title: 两天 1.9 万 star 的「MIT + No Claude」协议，我不会给 cpp-linter 换
summary: |
  Anthropic 说新的 Opus 不再帮外人做大模型预训练研究，自家内部的模型不受限。有人气得写了一份专门拉黑 Anthropic 的协议，两天 1.9 万 star。这份协议拿来抗议可以，拿来用不行，所以我的 cpp-linter 和 commit-check 都不换。
tags:
  - AI
  - Open Source
  - Thoughts
authors:
  - shenxianpeng
date: 2026-12-21
translate: false
---

12 月 18 日，Anthropic 发了一篇[博客](https://www.anthropic.com/news/expanding-safeguards-ai-research)，说从下一个 Opus 模型开始，Claude 不再帮人做大模型预训练方面的研究。训练数据、分词器、模型架构、优化器、scaling，问这些都会被拦下来。

被拦下来的请求，在官方 App 里会自动换成一个老一点的 Claude 来回答。（不拒绝你，只是给你换个上一代的。）

博客里还有一句：我们内部的研究模型没有这些限制。

很多人就是被这一句惹毛的。

第二天，克罗地亚一家做网站的小公司 The Shop 在 GitHub 上发了个仓库 [the-shop/mitnc](https://github.com/the-shop/mitnc)，里面是一份新协议，叫 MIT + NO CLAUDE，简称 MITNC-1.0。

内容很简单，跟 MIT 一样，谁都可以免费用、改、卖，只有 Anthropic 和它的关联公司不行。Claude、Claude Code、ClaudeBot 都被点了名。（README 里还顺手教你怎么在网站上屏蔽 Claude 的爬虫。）

这个仓库只有 1 个 commit，到今天已经 1.9 万多个 star。

我的 [cpp-linter](https://github.com/cpp-linter/cpp-linter-action) 做了好几年，被上千个仓库用着，star 才 150。（看来我缺的是在 LICENSE 里拉黑一家公司。）

还有人专门做了个统计页 [MITNC Pulse](https://mitnoclaude.org/)。按它不完全的统计，到 12 月 21 日，用上这个协议的仓库有 1 万多个，背后是 2000 多个账号。排第一的账号一个人就占了 369 个仓库。（手动一个个改的话，那得多大的气。）

也有后悔的，已经有 54 个仓库撤了，其中 38 个回到了 MIT。

还有个小插曲。有人拿 10 个协议扫描工具测了一下，9 个认不准 MITNC，其中 5 个直接把它认成了 MIT 或 Apache 2.0。（公司里靠扫描器把关的，可能都不知道自己用上了一个拉黑协议。）

那我会不会给 cpp-linter、commit-check 也换上？

不会。这份协议拿来抗议可以，拿来用不行。

第一，换了伤的是自己的用户。cpp-linter 的用户里有不少公司，公司法务看到一个没见过的协议，第一反应是先禁掉再说。而且它单独针对一家公司，按开源的定义已经不算开源了，它自己的 README 也承认，只能叫 source-available。我换了，Anthropic 没什么损失，先走的是我的用户。

第二，我自己就在用 Claude。我业余维护这几个项目，天天在用 Claude Code。这份协议的 FAQ 说，用户自己选什么工具是自由的，但不能明知故犯地把作品提供给 Anthropic。那我用 Claude Code 改自己的仓库，算不算提供？FAQ 的回答是，你自己去查服务商会保存什么、拿去干什么。（自己项目的协议，我自己都说不清有没有违约。）

第三，它拦不住 Anthropic。之前按 MIT 发出去的版本收不回来，爬虫想下载照样能下载。MITNC 的网站自己也写了，协议只能表明态度，拦不住下载。

但这件事本身，Anthropic 做得不地道。

卖给别人的模型要限，自家用的模型不限，这就是双重标准。它在同一篇博客里也说了，下一次大的预训练推迟了至少六周，内部用新模型做能力研究，也在试一个 14 天的等待期。可这些都是它给自己定的规矩，想改就能改，付钱的用户没得选。

稿子写完，12 月 21 日晚上我正准备睡觉，突然重启了一下 Claude Code，发现 [Opus 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) 已经发布了。前面说的「下一个 Opus」就是它，拦截也跟着上线了，被拦的请求会转给 Opus 5.5。

我又在 Reddit 上看到 Anthropic 的官方账号说，1 月 3 日之前，符合条件的 Pro、Max、Ultra 和 Team 套餐可以拿到最多双倍的用量。打开设置一看，我也有，还多送一次额度重置。

![Claude 设置里的用量页面，写着 2x usage and a free reset，作为节日礼物，1 月 3 日前最多双倍用量，另送一次额度重置](claude-2x-usage.png)

上面写的是「节日礼物」。这大概是官方为了挽回。

[去年圣诞](https://support.claude.com/en/articles/13163666-holiday-2025-usage-promotion)也翻过倍，只给 Pro 和 Max，一个星期。[今年](https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion)差不多两个星期，Team 也有，还送重置。三天前刚把人惹毛，这份礼物就比去年厚了一截。

有人已经画出来了，上周取消 Claude 的人，看到 Opus 5.6 又一把拐了回来。

![表情包：路牌直行是 Codex / Astra 6.3，右转是 Opus 5.6，一辆写着「上周取消 Claude 的所有人」的车急转弯冲向 Opus 5.6](everyone-who-cancelled-claude.jpg)

图源：X [@dharshan_tw](https://x.com/dharshan_tw/status/2135113338162192597)

所以真想让 Anthropic 疼，就别续费，比改 LICENSE 管用。1 万多个仓库换了协议，它没松口。怕大家退订，它马上送额度。

对我这种拿 Claude 写 CI 工具的人，这次限制基本没什么影响，一般的写代码不是它要拦的对象。

我的 Claude 订阅下个月照常续，cpp-linter 的 LICENSE 也不动。

## 参考

- [Anthropic，《Expanding our safeguards on AI research》（2026-12-18）](https://www.anthropic.com/news/expanding-safeguards-ai-research)
- [Anthropic，《Introducing Claude Opus 5.6 and Claude Sonnet 5.6》（2026-12-21）](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)
- [Claude 帮助中心，2026 年节日用量活动](https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion)
- [MITNC 仓库](https://github.com/the-shop/mitnc)
- [MITNC Pulse 48 小时报告（12 月 21 日的仓库数、撤回数和扫描工具测试）](https://mitnoclaude.org/blog/48-hours/)

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

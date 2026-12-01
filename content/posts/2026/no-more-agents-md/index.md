---
title: 我新开的项目，已经不写 AGENTS.md 了
summary: |
  一张只用一小段提示词做出来的幻灯片，一天被 800 多万人看过。我自己新开的项目也不再写 AGENTS.md：Claude Code 记得之前聊过什么，只在它犯了不想再犯的错时才加一条。论文和 OpenAI、Anthropic 的文档也在说同一件事，规则写少一点，效果反而更好。
tags:
  - AI
  - Claude Code
  - Coding Agent
  - Skills
authors:
  - shenxianpeng
date: 2026-11-30
---

上周 X 上有个很火的帖子，是一张幻灯片。

11 月 25 号，一个叫 Nikita 的开发者发了一个 Claude Artifact，名字叫 [The Last Boring Slide](https://x.com/fluxxrider/status/2125622238481371372)。

刚点开是一张很普通的幻灯片。过一会儿，它开始自己改自己，重新排版、改文案、换配色，一边讲一边改，讲的是智能爆炸。一天就有 [800 多万人](https://mactokyo.com/journal/last-boring-slide-claude-opus-5-6/)看过。（名字叫「最后一张无聊的幻灯片」，结果一点都不无聊）

![The Last Boring Slide 开头一段：普通的 Agenda 页，标题被删掉，然后一路变成各种风格的 Better（画面来自 @fluxxrider 的 Claude Artifact 镜像）](last-boring-slide.gif)

他说用的是还没发布的 Opus 5.6，可 Anthropic 没发过这个型号。倒是[有人](https://substack.com/@ruben/note/c-397319157)用现在的 Opus 5.5 贴同样的提示词，也做出来了。所以型号咱先不管。

我觉得最有意思的是这个提示词。它没告诉 AI 设计规范是什么、用什么配色，更没有 Skill，就一小段话，大概是：「做一个关于 AI 未来和智能爆炸的演示，做成你做过最惊艳的那种。」最后一句是 Good luck, Claude.

要是给它挂一份公司的 PPT 规范，标题几号字、一页几条都定死，做出来的大概就是一份很正常的汇报材料。这次什么都没限制它，反倒做出了这么惊艳的东西。

这一点我最近想了很久。我觉得 Skill 的作用，可能越来越不明显了。

拿我自己来说，新开的项目，我已经不写 AGENTS.md 了。

AGENTS.md 刚火的时候我也用过，还写过文章，比如 [pi 项目的 AGENTS.md 和 CONTRIBUTING.md](/zh-cn/posts/2026/pi-contributing-philosophy/)，都挺有意思。但现在，别的仓库的 AGENTS.md 怎么写的，我几乎不看了。（以前是学习资料，现在是别人家的家规）

因为我一直用的就是 Claude Code。我主要的项目都在 Claude 里建了 Project，跟它的沟通都在里面，过去聊过什么，它大概都记得。所以我不需要再专门告诉它什么。

Claude 可以说是一个高级工程师。你限制它，它就按你原来的想法去做；你不限制它，有时候会做出你根本没想到的东西，而且更好。

所以我现在的提示词越来越随意。拿起手机，跟它说说我要做什么，再说说我大概的想法，然后让它去 research，或者参考一下别的项目。

尤其是做网站。像「做一个审美很高的网站」这种话，它就能做出很惊艳的东西。这种写法我以前从来没想过。（以前我会先把色号、字体、间距列一页纸）

不写的另一个原因是维护。代码要维护，AGENTS.md 也得跟着维护，工具一变、模型一换，里面写的东西可能就过时了。

真要加，我只在它犯了错、而且我不想它再犯的时候加一条。Claude Code 的作者 Boris Cherny [年初也说过](https://threadreaderapp.com/thread/2007179832300581177.html)，他们团队就是这么做的：看到 Claude 做错了什么，就往 CLAUDE.md 里加一条。

也有人专门测过，不写反而更好。

今年 2 月，苏黎世联邦理工有篇[论文](https://arxiv.org/abs/2602.11988)专门测 AGENTS.md：几个编码 agent 跑下来，任务成功率没提高，花的钱反而多了 20% 以上。（多花的那 20%，大概就是它在认真读我们写的说明）

OpenAI 给 GPT-5.6 写的[提示词指南](https://developers.openai.com/api/docs/guides/prompt-guidance-gpt-5p6)也说，把重复的规则和例子删掉，他们内部的测试分数涨了 10% 到 15%，token 少用了四到六成。

Anthropic 自己的[博客](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills)也写过：模型不挂 Skill 也能通过测试的话，这个 Skill 没坏，只是不再需要了。

我自己发版也是这样。以前给 [mkdocs-ng](https://github.com/mkdocs-ng/mkdocs) 发版，我还专门写过一个生成 release notes 的 Skill，现在完全不用它来生成 release notes 了。

有时候发布我都不自己点，直接告诉它要发哪个版本，它会把 release notes 和发布前该做的事都准备好。我只需要看完 PR，让它合并、发布就行，draft release 我都不用点开。

当然，Skill 也不是就这么死了。有些东西 AI 确实不知道：只有这个项目才有的事实，必须按顺序跑的步骤，还有怎么才算做完。这些它自己猜不到，还是得写下来告诉它。

除此之外，我觉得不太需要再维护 Skill 了。

我猜明年这个时候，这份清单会更短。

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

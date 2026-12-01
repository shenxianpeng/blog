---
title: I No Longer Write AGENTS.md for New Projects
summary: |
  A slide deck made from one short paragraph of prompt got more than 8 million views in a day. I have stopped writing AGENTS.md for my new projects too: Claude Code remembers what we talked about, and I only add a line when it makes a mistake I don't want repeated. A paper and the OpenAI and Anthropic docs point the same way: fewer rules, better results.
tags:
  - AI
  - Claude Code
  - Coding Agent
  - Skills
authors:
  - shenxianpeng
date: 2026-11-30
---

Last week one of the hottest posts on X was a slide deck.

On November 25, a developer named Nikita posted a Claude Artifact called [The Last Boring Slide](https://x.com/fluxxrider/status/2125622238481371372).

When you open it, it's a very plain slide. After a moment it starts editing itself: new layout, new copy, new colors, changing as it talks. The topic is the intelligence explosion. [More than 8 million people](https://mactokyo.com/journal/last-boring-slide-claude-opus-5-6/) saw it within a day. (It's called "the last boring slide", and it is not boring at all.)

![The opening of The Last Boring Slide: a plain Agenda slide deletes its own title, then turns into one stylised "Better" after another (captured from a mirror of the Claude Artifact by @fluxxrider)](last-boring-slide.gif)

He said it was made with an unreleased Opus 5.6, but Anthropic has never shipped a model by that name. [Someone else](https://substack.com/@ruben/note/c-397319157) pasted the same prompt into today's Opus 5.5 and got it working too. So let's leave the model question aside.

What I find most interesting is the prompt. It doesn't tell the AI what design rules to follow or which colors to use, and there's no Skill. It's one short paragraph, roughly: "Make a presentation on the future of AI and the intelligence explosion, the most amazing one you've ever made." The last line is: Good luck, Claude.

If you attached a company PPT style guide, with fixed title font sizes and a maximum number of bullets per slide, you would probably get a perfectly normal status report. This time nothing held it back, and it produced something stunning.

I've been thinking about this for a while. I think Skills matter less and less.

Take me as an example. For new projects, I no longer write an AGENTS.md.

When AGENTS.md first got popular I used it, and I even wrote about it, for example [pi's AGENTS.md and CONTRIBUTING.md](/posts/2026/pi-contributing-philosophy/), which were both fun to read. These days I almost never look at how other repositories write theirs. (It used to be study material. Now it's someone else's house rules.)

That's because Claude Code is the agent I use all the time. My main projects each have a Project in Claude, all my conversations with it happen there, and it roughly remembers what we've talked about. So I don't need to tell it anything special.

Claude is like a senior engineer. If you constrain it, it does things the way you already had in mind. If you don't, it sometimes comes up with things you never thought of, and they're better.

So my prompts keep getting more casual. I pick up my phone, tell it what I want to do and roughly what I'm thinking, then let it do the research or look at other projects for reference.

Websites especially. Something like "make a website with really good taste" is enough for it to build something impressive. I would never have thought to write a prompt like that before. (I used to list hex codes, fonts and spacing on a full page first.)

The other reason I don't write it is maintenance. You maintain the code, and then you also have to maintain AGENTS.md. Once the tools change or the model is swapped, what's written there can easily go stale.

If I do add something, it's only when it made a mistake I don't want it to repeat. Boris Cherny, who created Claude Code, [said early this year](https://threadreaderapp.com/thread/2007179832300581177.html) that his team works the same way: whenever they see Claude do something wrong, they add a line to CLAUDE.md.

People have also measured this, and writing less does better.

In February, a [paper](https://arxiv.org/abs/2602.11988) from ETH Zurich tested AGENTS.md-style files directly. Across several coding agents, task success did not improve, while cost went up by more than 20%. (That extra 20% is probably the agent dutifully reading our instructions.)

OpenAI's [prompting guide](https://developers.openai.com/api/docs/guides/prompt-guidance-gpt-5p6) for GPT-5.6 says the same thing: after removing repeated rules and examples, their internal eval scores went up 10 to 15%, with 41 to 66% fewer tokens.

Anthropic's own [blog](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills) puts it this way: if the model passes your evals without the skill loaded, the skill isn't broken, it's just no longer necessary.

My releases work like this too. When I released [mkdocs-ng](https://github.com/mkdocs-ng/mkdocs) I used to write a draft of the release notes skill and use it to create release notes. Now I don't write them at all.

Sometimes I don't even press the release button. I just tell it which version to ship, and it prepares the release notes and everything that has to happen before the release. I review the PR, tell it to merge and release, and that's it. I don't even open the draft release.

Of course, Skills aren't dead. There are things the AI really can't know: facts that only exist in this project, steps that must run in a fixed order, and how to tell when the job is done. It can't guess those, so they still need to be written down.

Beyond that, I don't think Skills need much maintaining anymore.

My guess is that by this time next year, that list will be even shorter.

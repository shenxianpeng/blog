---
title: Jenkins Finally Has Its Own zizmor
summary: |
  Dockerfiles have hadolint and GitHub Actions has zizmor, but Jenkinsfiles never had a tool that checks syntax and security without connecting to Jenkins. With 2.0, jenkinsfilelint started over: renamed jenkins-lint, rewritten in Rust, and offline by default.
tags:
  - Jenkins
  - Pipeline
  - Security
  - Open Source
authors:
  - shenxianpeng
date: 2026-12-02
---

If you use GitHub Actions, you've probably heard of zizmor, right?

zizmor is a static analysis tool written in Rust that looks specifically for security problems in GitHub Actions. I think it has become the de facto standard for static checks on GitHub Actions. So if your GitHub repositories haven't been through it yet, pick a day when you're in a good mood and give it a try.

Another example: hadolint. Anyone who has written a Dockerfile knows it.

Docker later shipped its own checks (`docker build --check`), but hadolint is still the de facto standard for linting Dockerfiles. Maybe it's because it came first: it had already won users' minds.

As for me, I rarely use Docker's own checks. I'm used to hadolint, and I'm not switching.

Also, hadolint is written in Haskell and ships as a static binary, so it's awkward to set up in CI, especially in pre-commit. The official hooks leave two options: use Docker, or install it yourself first with something like Homebrew.

That's unfriendly to users, and the [issue](https://github.com/hadolint/hadolint/issues/886) about it sat open in the official repository for three years. I eventually packaged it as a Python package, which solved the problem. I also offered to contribute it upstream, but so far they haven't said yes.

Still, my [hadolint-pre-commit](https://github.com/shenxianpeng/hadolint-pre-commit) has more or less become hadolint's default pre-commit hook. The downloads say it: [hadolint-py](https://pypi.org/project/hadolint-py/) was downloaded more than 180,000 times last month. (Upstream didn't take it, but users did.)

People use it because then they don't have to keep up with upstream themselves. When upstream releases a new version, I follow.

Back to Jenkins. jenkins-lint is to Jenkinsfiles what:

- hadolint is to Dockerfiles
- zizmor is to GitHub Actions

## Everyone else has one. What about Jenkins?

Jenkins does offer a way to check a Jenkinsfile, but it has to talk to a controller every time. It asks the controller which steps it has, and reports an error when your file doesn't match.

The point is to know the Jenkinsfile is fine before you commit, rather than commit, run the job, and watch it fail.

Security gets even less attention. If Groovy interpolation passes a secret to `sh`, Jenkins only warns that it's insecure in the build log, once the build is already running. After the warning, life goes on, and few people go back to fix it.

For security and best practices, a static checker that's actually good to use has always been missing.

## What I did before

In 2025 I built such a tool for Jenkins, called jenkinsfilelint, and wrote a post about it at the time. It was a pre-commit hook that sent your Jenkinsfile to a Jenkins controller for validation. Later the project moved into the Jenkins organization.

But once it was an official Jenkins project, I felt more and more that this approach wasn't good enough, or elegant enough. It worked, but the experience wasn't great.

That wasn't entirely jenkinsfilelint's fault: Jenkins itself has no static Jenkinsfile check. There used to be the Jenkinsfile Runner project, but it hasn't had a new release in more than three years.

So I offered two ways:

1. Connect to your own controller. That usually takes the controller's URL, a username and a token. How do you manage those credentials? You can't commit them to the repository. So for local static checks, the experience still wasn't good.
2. Start a controller in Docker on the spot and validate against it. That has two problems: it's slow, with 20 to 40 seconds the first time, and you need Docker, which is the same problem I had solved for hadolint.

So it worked, but I was never happy with it. (Who else has been embarrassed by their own tool?)

## 2.0: starting over

Then I had a bold idea: if Jenkinsfile Runner wasn't going to help, I'd start over with no baggage! GitHub Actions has zizmor, so why can't Jenkins have its own?

So I bit the bullet and, in 2.0, dropped both of 1.x's defaults: it no longer connects to a controller by default, and Docker is gone. From 2.0 on, Docker has nothing to do with it.

1.x relied mainly on a controller. 2.0 checks offline by default, and connecting to a controller is an option (`--remote`). (Maybe in 3.0 I'll drop `--remote` too and make it a pure static checker.)

Also, 1.x was mostly Python, and 2.0 is Rust. Why? Rust is everywhere in this kind of static analysis tool: zizmor is written in Rust, and so are uv and ruff in the Python world. To get this to zizmor's level, a rewrite was unavoidable. Chasing a Rust linter with a Python one would be like chasing the subway on a shared bike.

To make sure it gets things right, I scanned 17,470 public Jenkinsfiles and shared library files on GitHub, compared 17,373 of them with Jenkins one by one, and built the static analysis up bit by bit.

Installing it takes two lines:

```bash
pip install jenkins-lint
jenkins-lint .
```

No Jenkins, no Docker, no JVM.

## What it checks

In those 17,470 public files, jenkins-lint found 2,105 with a high-severity problem, and 1,460 that put a secret straight into a shell command. The most common form looks like this:

```groovy
sh "npm publish --token ${TOKEN}"
```

The double quotes make Groovy put the secret into the script, and once the build runs, it sits in the process arguments. jenkins-lint points it out, and `--fix --unsafe-fixes` can fix it for you, so that the shell reads it from the environment.

Briefly, what else it does:

- **Syntax and Declarative structure**: errors use Jenkins's own wording where it has one.
- **Security**: branch name and pull request title injection, secret interpolation, steps that run on the controller, unpinned shared libraries and images, and `input` that anyone may approve: 6 rules in all.
- **Step parameters**: since 2.2, give it your `plugins.txt` or a step list exported from Jenkins, and it catches typos like `junit testResultz:` offline.
- **Old repositories**: hundreds of findings on the first run? Don't panic. `--write-baseline` records them, and from then on only new ones fail.
- **Runs anywhere**: pre-commit, GitHub Actions, and Jenkins itself.

Speed is no problem either: 17,470 files, 3.8 million lines, 13 seconds on one core.

## Why me

My history with Jenkins goes back to 2011. I was at JD.com then, and that was my first time using it. Nothing fancy: Freestyle jobs, configured by clicking around. Back then it wasn't even called Jenkins yet. It was Hudson, and it was renamed later. Plenty of people probably don't know it had an earlier name.

I've used Jenkins ever since, all the way from Freestyle to Pipeline.

Along the way I almost wrote a book about Jenkins. At the time there were only one or two Jenkins books in Chinese. I really wanted to write one, and I even signed a contract with Tsinghua University Press. But I was too busy. Finishing it would have taken six months to a year, so in the end I told the publisher, on my own, that I couldn't do it for personal reasons. (Signing a contract and then running off: I'm still a little embarrassed about that.)

The book never happened, but I never stopped using Jenkins.

Now, linters. Around 2022 I created the cpp-linter organization. I think it's now the best lint workflow for C/C++ projects. Thousands of open source projects use it, plus more in private repositories that nobody can count. cpp-linter was the first hint that I'd end up building linters.

Later, DevOps work got me into hadolint, open source got me into zizmor, Python projects got me into uv, and then came Rust. From Jenkins to open source, to linters, to Rust, I've walked pretty much the whole road.

In 2025 I had in fact already written half a Jenkins linter: the jenkinsfilelint I described above, written in Python, built on existing infrastructure, and still needing a Jenkins server.

2026 is different. AI models have become far more capable, and Rust has a natural edge for this kind of tool, so I could think big and actually build it. Put all of that together, and I think I'm the person best placed to do this.

So last month, I did it.

From here, I'll keep working on jenkins-lint as a long-time Jenkins user, an open source author, and the author of cpp-linter. I hope it ends up being what I said on X:

> hadolint for Dockerfiles, zizmor for GitHub Actions, and now jenkins-lint for Jenkinsfiles.

## Finally

There is an English introduction on the [jenkins.io blog](https://www.jenkins.io/blog/2026/11/30/jenkins-lint/), and every rule and option is in the [docs](https://jenkinsci.github.io/jenkins-lint/). If it gets something wrong or misses something, please [open an issue](https://github.com/jenkinsci/jenkins-lint/issues).

Go run `jenkins-lint .` and see how many highs your Jenkinsfiles have.

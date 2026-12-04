---
title: Docker Says It's 19.5x Faster Than WSL 2, So I Read the Test Conditions
summary: |
  Docker VMM, Docker's own virtualization layer, is now GA in Docker Desktop 4.101, and the number everyone shares is "19.5x faster than WSL 2". The number is real, but it measures the first search of code kept on the Windows drive, which is exactly the slowest way to use WSL 2. On Windows, its real rival is Hyper-V.
tags:
  - Docker
  - WSL
  - Windows
  - DevOps
authors:
  - shenxianpeng
date: 2026-12-02
---

On December 1, Docker published an announcement: Docker VMM, the virtualization layer they wrote themselves, is now generally available.

The number everyone has been sharing since then: 19.5x faster than WSL 2.

The number is real. The table is at the bottom of the [official blog post](https://www.docker.com/blog/announcing-docker-vmm-ga/). On Windows, the first search of a large codebase takes 144 seconds on WSL 2 and 7.39 seconds on Docker VMM. (144 seconds is enough to make a cup of tea, come back, and still stare at the progress bar for a while.)

![Docker's Windows benchmark table: first code search takes 144 s on WSL 2, 51.9 s on Hyper-V and 7.39 s on Docker VMM (image from Docker's official blog)](windows-benchmark.png)

But after reading the whole post, I found a few conditions in front of that number, and most reposts left them out.

First, what it is.

To run Linux containers on Mac and Windows, Docker Desktop actually starts a Linux VM behind the scenes. Until now that VM was borrowed: Apple's Virtualization framework on Mac, WSL 2 or Hyper-V on Windows, QEMU on Linux.

Now Docker has written its own, called Docker VMM. It works on all three systems and ships with Docker Desktop 4.101.

One of their reasons is very down to earth: they can build new features without waiting for someone else's roadmap. (Anyone who has ever been blocked by an upstream project knows that feeling.)

Now, the conditions behind 19.5x.

One: the test is on Windows, with the code on the Windows drive, shared into the container through a bind mount.

That is exactly the slowest way to use WSL 2. Docker says so at the end of its own post: if you use WSL 2, Docker recommends keeping your code inside the WSL file system, which is much faster. (It's like asking the other runner to race in slippers.)

Back in 2022 I wrote a post about [WSL + VS Code + Docker Desktop](/posts/2022/wsl/), and the demo there clones the code into the home directory inside WSL. (So the 2022 me had already stepped around this 19.5x.)

Two: it measures the first search after you open a project, the one you run right after opening your editor.

Three: change the task and the gap gets smaller. In the same table, the first search on Mac is 2.6x faster; installing dependencies, which means lots of small files, is 4.6x faster than WSL 2; building an image is only 1.2x faster than WSL 2, and about the same as Hyper-V.

![Docker's bar chart: searching a large codebase, git worktree, and many small files, each compared with Apple Virtualization, WSL 2 and Hyper-V (image from Docker's official blog)](project-folder-benchmark.png)

Checking out a second working copy with git worktree is 6.8x faster than WSL 2, 408 seconds against 60. That one is in the table too.

Docker's own headline says "common real-world tasks are about twice as fast". (The people who wrote the announcement are more modest than the people sharing it.)

Memory is the same story.

Docker VMM gives memory back to your machine after containers finish. Docker has a chart for it, and it's true.

But the same chart also shows that WSL 2 already gives memory back, just a bit slower, with a longer tail on the curve. The ones that hold on to it the whole time are Hyper-V and Apple Virtualization on Mac. (The Hyper-V line stays flat at the top and never comes down.)

![Docker's memory chart: after the job, Docker VMM and WSL 2 both return memory, while Hyper-V and Apple Virtualization keep holding it (image from Docker's official blog)](memory-released.png)

So on Windows, I think Docker VMM's real rival is Hyper-V: isolation as strong as Hyper-V's, memory returned like WSL 2, and code search 7x faster than Hyper-V.

A few more details that are easy to miss.

On Windows it only supports x86. Windows laptops with Arm chips can't use it yet.

If you already have Docker Desktop, upgrading doesn't switch you over; you stay on your current backend. To try it, go to Settings > General > Virtual Machine Options and pick it yourself. You can switch back if you don't like it. (No forced move.)

![The Docker Desktop settings dropdown for choosing Docker VMM (image from Docker's official blog)](settings-vmm.png)

For new installs, Docker says it will gradually become the default.

My take: if you use the Hyper-V backend on Windows, or keep your code on the Windows drive, it's worth switching and trying it. If you already keep your code inside WSL as Docker recommends, don't get excited about 19.5x yet. Docker published reproduction steps, so run them yourself first.

Before you look at a benchmark, look at the track it was run on.

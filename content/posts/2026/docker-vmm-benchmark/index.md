---
title: Docker 说比 WSL 2 快 19.5 倍，我把测试条件翻了一遍
summary: |
  Docker 自己写的虚拟机层 Docker VMM 在 Docker Desktop 4.101 正式 GA，转得最多的是「比 WSL 2 快 19.5 倍」。这个数是真的，但测的是代码放在 Windows 盘上的第一次搜索，正好是 WSL 2 最慢的用法。在 Windows 上，它真正的对手是 Hyper-V。
tags:
  - Docker
  - WSL
  - Windows
  - DevOps
authors:
  - shenxianpeng
date: 2026-12-02
---

12 月 1 号，Docker 发了一篇公告：自己写的虚拟机层 Docker VMM 正式 GA 了。

这两天转得最多的是一个数字：比 WSL 2 快 19.5 倍。

这个数是真的，表格就在[官方博客](https://www.docker.com/blog/announcing-docker-vmm-ga/)最底下。在 Windows 上第一次搜一个大代码库，WSL 2 要 144 秒，Docker VMM 只要 7.39 秒。（144 秒，够我泡杯茶回来，再盯着进度条发会儿呆）

![Docker 官方的 Windows 测试表：第一次搜索代码 WSL 2 144 秒、Hyper-V 51.9 秒、Docker VMM 7.39 秒（图片来自 Docker 官方博客）](windows-benchmark.png)

但我把整篇翻完，发现这个数字前面还有几个条件，转发的时候大多没带上。

先说它是什么。

在 Mac 和 Windows 上跑 Linux 容器，Docker Desktop 背后其实开了一台 Linux 虚拟机。以前这台虚拟机是借别人的：Mac 上用苹果的 Virtualization framework，Windows 上用 WSL 2 或 Hyper-V，Linux 上用 QEMU。

现在 Docker 自己写了一个，就叫 Docker VMM，三个系统都能用，Docker Desktop 4.101 开始带。

他们给的理由里有一句挺实在：以后做新功能，不用再等别人的路线图。（这句话，每个被上游卡过的开发者应该都有体会）

再说 19.5 倍的条件。

第一，测的是 Windows，代码放在 Windows 盘上，再通过 bind mount 共享进容器。

这恰好是 WSL 2 最慢的用法。Docker 自己在文末也写了：用 WSL 2 的话，官方建议把代码放在 WSL 自己的文件系统里，那样快得多。（等于让对手穿着拖鞋上场比赛）

我 2022 年写过一篇 [WSL + VS Code + Docker Desktop](/zh-cn/posts/2022/wsl/) 的文章，里面演示的就是把代码 clone 到 WSL 自己的 home 目录下。（四年前的我，算是提前躲开了这个 19.5 倍）

第二，测的是打开项目后的第一次搜索，就是你刚打开编辑器，全局搜一下的那一次。

第三，换个场景，差距就小了。同一张表里，Mac 上第一次搜索快 2.6 倍；装依赖那种大量小文件读写，比 WSL 2 快 4.6 倍；构建镜像只比 WSL 2 快 1.2 倍，跟 Hyper-V 基本打平。

![Docker 官方条形图：搜索大代码库、git worktree、读写大量小文件三项，分别对比苹果虚拟化、WSL 2 和 Hyper-V（图片来自 Docker 官方博客）](project-folder-benchmark.png)

用 git worktree 再签出一份工作副本，比 WSL 2 快 6.8 倍，408 秒对 60 秒，这个也在表里。

官方自己写的是「常见任务大概快两倍」。（发公告的比转发的还克制）

内存这件事也一样。

Docker VMM 在容器跑完后，会把内存还给系统，官方有图，这是真的。

但同一张图上也画着，WSL 2 本来就会还，只是慢一点，曲线拖了个尾巴。从头到尾占着不放的，是 Hyper-V 和 Mac 上的苹果虚拟化。（Hyper-V 那条线一直横在最上面，一点都不带往下掉的）

![Docker 官方内存图：任务跑完后 Docker VMM 和 WSL 2 都把内存还回去，Hyper-V 和苹果虚拟化一直占着（图片来自 Docker 官方博客）](memory-released.png)

所以在 Windows 上，我觉得 Docker VMM 真正的对手是 Hyper-V：隔离做得跟 Hyper-V 一样，内存像 WSL 2 一样会还，搜代码比 Hyper-V 快 7 倍。

还有几个容易漏掉的细节。

Windows 只支持 x86，用 Arm 处理器的 Windows 笔记本暂时用不了。

已经装了 Docker Desktop 的，升级后不会自动换，还是原来的后端。想用就自己去 Settings > General > Virtual Machine Options 里选，不喜欢还能切回去。（不用担心被强制搬家）

![Docker Desktop 设置页里选择 Docker VMM 的下拉框（图片来自 Docker 官方博客）](settings-vmm.png)

新装的用户，官方说会逐步默认用 Docker VMM。

我的看法：如果你在 Windows 上用的是 Hyper-V 后端，或者代码就放在 Windows 盘上，值得切过去试试。如果你已经按官方建议把代码放在 WSL 里，先别急着为 19.5 倍激动，官方给了复现步骤，自己跑一遍再说。

看跑分之前，先看它是在什么场地上跑的。

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

---
title: "cpp-linter 2.0 和 cpp-linter-action v3 发布：用 Rust 重写，起点是一个 issue"
summary: |
  cpp-linter 2.0 由 Brendan Doherty 用 Rust 重写，运行它的 cpp-linter-action v3 也一起发布了。这篇讲它们的来历：2021 年一个问“欢迎贡献吗？”的 issue。文末是从 v2 升级到 v3 要注意的地方。
tags:
  - cpp-linter
  - clang
  - Open Source
authors:
  - shenxianpeng
date: 2026-12-21
series: ["cpp-linter"]
series_order: 5
---

> 英文原文发表在 cpp-linter 官方博客：[cpp-linter 2.0 and cpp-linter-action v3: rewritten in Rust, started by one issue](https://cpp-linter.github.io/blog/2026/12/21/cpp-linter-2-0/)。中文版做了改写，不是逐句翻译。

上周，我们发布了用 Rust 重写的 cpp-linter 2.0，以及运行它的 cpp-linter-action v3。

大多数项目升级到 v3 只要改一行，细节放在[文末](#有什么新变化)。先说说 Rust 版是怎么来的。它的核心是另一位维护者 Brendan Doherty（[@2bndy5](https://github.com/2bndy5)）写的。

![cpp-linter 时间线：2021 年 8 月 issue #3，2021 年 10 月 Action 跑在 Python 核心上，2022 年 4 月成立 cpp-linter 组织，2023 年 12 月开始用 Rust 重写，2026 年 12 月发布 cpp-linter 2.0 和 cpp-linter-action v3](timeline.png)

## “欢迎贡献吗？”

2021 年，我在做 C/C++ 项目，想让每个 Pull Request 都自动跑一遍 clang-format 和 clang-tidy。当时找到一个 GitHub Action，能做一部分，但已经没人维护了。我就 fork 了过来，一边用一边给自己打补丁。它只是我放在 GitHub 上的一段代码而已。

2021 年 8 月 17 日，一个我不认识的人开了 [issue #3](https://github.com/cpp-linter/cpp-linter-action/issues/3)，标题是 “open to contributions?”：

> I was wondering if you'd be open to contributions.

之前从来没人这样问过我。我说欢迎。接下来六周，Brendan 提了十个 issue 和 PR；到 10 月，这个 Action 已经跑在他写的 Python 核心上了。

我真正开始做开源，就是从这个 issue 开始的。我到今天还在做开源，也是因为它。

## 从一个仓库到一个组织

项目很快就不适合放在我的个人账号下了。2022 年春天，我们把它搬到了 [cpp-linter](https://github.com/cpp-linter) 组织，然后一起把其余的部分做了出来：

- Python 核心拆到独立仓库 [cpp-linter](https://github.com/cpp-linter/cpp-linter)，这样它在任何 CI 里都能跑，不限于 GitHub Actions。这就是 cpp-linter v1。
- Action 从 Docker action 改成 composite action，macOS 和 Windows runner 上也能用了。
- [clang-tools-pip](https://github.com/cpp-linter/clang-tools-pip) 用来安装你指定版本的 clang-format 和 clang-tidy。这些工具我们自己也在分发：LLVM 12 到 23、六个平台的[静态二进制](https://github.com/cpp-linter/clang-tools-static-binaries)，[Docker 镜像](https://github.com/cpp-linter/clang-tools-docker)，以及 [Python wheel](https://github.com/cpp-linter/wheels)。
- [cpp-linter-hooks](https://github.com/cpp-linter/cpp-linter-hooks) 把同样的检查带到了 pre-commit。

工具是 LLVM 做的。我们做的是它们周围的事：让它们好装，在 CI 里好跑。

## Rust 版

2023 年 12 月，Brendan 提议把 cpp-linter 移植到 Rust，12 月 22 日他建了 [cpp-linter-rs](https://github.com/cpp-linter/cpp-linter-rs) 仓库。三年、300 多次提交之后，它成了 cpp-linter 2.0。

核心代码是 Brendan 用晚上和周末的时间一行行手写的。最后几个月我也加入进来，用 Claude Code 补了一部分修复和功能。AI 帮了不少忙，尤其是 Claude Code 用上 Opus 5.5 以后。

## 远程合作

我和 Brendan 从没见过面，也没视频通话过。刚开始合作时，我在中国，他在美国；后来我搬到了立陶宛。我们几乎所有的合作都在 GitHub 的 issue 和 PR 里完成，偶尔发几封邮件。

唯一的例外是，我做了一批 [cpp-linter T 恤](https://cpp-linter.github.io/sponsor/#about-the-t-shirts)，给他寄了两件。如果哪天我去到他所在的城市，很想和他当面见一见。

<img src="t-shirt.jpg" alt="一件黑色的 cpp-linter T 恤" width="360" style="border-radius: 8px;">

开源教会了我很多，其中不少是在和 Brendan 的合作里学到的。对已经能跑的代码，我们也常在 review 里花很多时间，让它更好读、更干净。

## 为什么还在做

cpp-linter 是我们用业余时间维护的。它没给我们带来任何收入，我们也从来没有过赞助者。

看到有人在用，我们就有动力继续做下去。目前有超过 570 个公开仓库在用 cpp-linter-action，其中有 [AWS s2n-tls](https://github.com/aws/s2n-tls)、[Bloomberg BlazingMQ](https://github.com/bloomberg/blazingmq)、[Nextcloud Desktop](https://github.com/nextcloud/desktop)、[libvips](https://github.com/libvips/libvips)、[IREE](https://github.com/iree-org/iree) 和 [Apache ORC](https://github.com/apache/orc)。我们的静态二进制已经被下载了超过 50 万次。完整名单见[谁在用 cpp-linter](https://cpp-linter.github.io/showcase/)。

## 有什么新变化

### cpp-linter 2.0

cpp-linter 2.0 更快了。它并行检查文件，没改动的文件直接复用缓存的 clang-tidy 结果。它能自己安装你要的 clang 工具版本（`--version 21` 或 `latest`），把两个工具的修改建议放进同一次 PR review，用 `--fix` 直接应用修复，还能输出 SARIF 给 GitHub code scanning，或者输出 GitLab 的 Code Quality 报告。可以从 PyPI、npm 或 crates.io 安装。

详见 [release notes](https://github.com/cpp-linter/cpp-linter-rs/releases/tag/cpp-linter/v2.0.0)。如果你在用 cpp-linter 1.x，请看[迁移指南](https://cpp-linter.github.io/cpp-linter-rs/migration/)。

### cpp-linter-action v3

v3 直接运行 cpp-linter 2.0 的单个二进制文件，并用 SHA-256 校验。runner 上不再额外装任何东西：不需要 Python、uv，也不需要 Nushell。它并行检查文件，把 clang-tidy 和 clang-format 的建议放进同一次 PR review；打开 `auto-fix` 时，clang-tidy 的修复也会一起提交；设置 `sarif-file` 可以输出 SARIF 给 GitHub code scanning。

大多数 workflow 升级只要改一行：

```diff
-      - uses: cpp-linter/cpp-linter-action@v2
+      - uses: cpp-linter/cpp-linter-action@v3
```

合并之前，先确认这几点：

- 检查不通过时，这一步现在会失败。想保留 v2 的行为，设置 `strict: false`。
- 部分默认值变了：`style: file` 和 `tidy-checks: ''` 会跟随你仓库里的 `.clang-format` 和 `.clang-tidy`；`lines-changed-only` 默认是 `true`；`step-summary` 默认是 `true`；`version` 默认是 `latest`；PR 上只发一条 thread comment，之后原地更新。
- `tidy-review` 和 `format-review` 现在是 `pr-review` 的别名。

`@v2` 还能继续用，会继续收到 bug 和安全修复。详见 [release notes](https://github.com/cpp-linter/cpp-linter-action/releases/tag/v3.0.0) 和[迁移指南](https://cpp-linter.github.io/cpp-linter-action/migration/#migrating-to-v3)。

## 谢谢

谢谢 Brendan，谢谢你 2021 年的那个 issue，也谢谢你的 Rust 重写。也谢谢每一位贡献过代码、报告过 bug、试用过 release candidate 的朋友。

如果 cpp-linter 对你的项目有帮助，欢迎给 [cpp-linter-action](https://github.com/cpp-linter/cpp-linter-action) 和 [cpp-linter-rs](https://github.com/cpp-linter/cpp-linter-rs) 点个 Star，让更多人能找到它们。

---

转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」

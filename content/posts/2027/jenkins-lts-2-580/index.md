---
title: Jenkins 2.580 LTS 升级记录：老版本升上来会坏什么
summary: |
  从 2.580 开始，Jenkins 每出一条 LTS 线，我就把老版本真的升上去跑一遍，记下会坏什么。这是第一篇：38 条老 LTS 线升到 2.580.3，哪些能直接换核心，哪些起不来，哪些看着没事其实丢了配置。
tags:
  - Jenkins
  - Troubleshooting
  - DevOps
authors:
  - shenxianpeng
date: 2027-01-01
series: ["Jenkins LTS 升级记录"]
series_order: 1
---

Jenkins 大约每 12 周出一条新的 LTS 线，官方每次都会发一份升级指南，写的是这一版改了什么。我更想知道的是，从我现在的版本升上去会坏什么。

所以从 2.580 这条线开始，每出一条 LTS，我就把老版本真的升上去跑一遍，写一篇记录，一版不落。这是第一篇。

2.580 这条线一共出了三个版本：2.580.1（2026-09-30）、2.580.2（2026-10-28）和 2.580.3（2026-11-25）。下面的结果都是升到 2.580.3 跑出来的。

## 先说结论

- 2.580 只能跑在 Java 21 或 Java 25 上，controller 和 agent 都一样。
- 现在在 **2.479.3 或更新**：换好 Java，换核心，再更新插件就行。
- 在 **2.440.3 到 2.462.3**：只换核心，300 个常用插件都能加载。但如果你用 LDAP 登录，升完以后所有人都登不上。
- 在 **2.361.4 到 2.426.3**：Jenkins 能起来，也没有插件失败，但有几个插件丢了功能，配置可能跟着丢。
- 在 **2.346.3 或更老**：不要直接换 war。这 21 条线里有 12 条直接起不来。
- 不管从哪条线出发，分步升级走到 2.580.3，所有插件都能加载。

## 怎么测的

- **起点**：38 条 LTS 线各自的最后一个版本，从 2.60.3 到 2.568.3。按 2026 年 3 月的 Jenkins 使用统计，它们覆盖了 234,780 个上报数据的 controller 里的 79.1%。
- **插件**：每条线上装机量最高的 100 个和 300 个插件，每个都取这条线能装的最新版本。
- **三种跑法**：原样启动一次，确认起点是好的；只把核心换成 2.580.3，插件不动；按分步路线走，每一站换上那一站该用的插件版本。
- 全部用官方 Docker 镜像，不联网，Jenkins 以“从旧版本升级”的状态启动。一整轮是 328 次启动。

表里说的“插件失败”，是 Jenkins 没有加载这个插件。“部分加载”是插件加载了，但它的某些扩展没起来，对应的功能就没了。

跑这些用的工具是我写的 [jenkins-upgrade][tool]，开源的。

## 从你的版本升上来会怎样

下面是装 300 个插件的结果。

| 你现在的版本 | 只换核心到 2.580.3 | 测过能走通的路线 |
|---|---|---|
| 2.479.3 ～ 2.568.3 | 全部加载 | 直接到 2.580.3（Java 21） |
| 2.440.3 ～ 2.462.3 | 全部加载 | 2.541.3（Java 17）→ 2.580.3（Java 21） |
| 2.401.3 ～ 2.426.3 | 能起来，2 到 3 个插件部分加载 | 同上 |
| 2.361.4 ～ 2.387.3 | 能起来，5 个插件部分加载 | 同上 |
| 2.346.3 | **起不来** | 同上 |
| 2.319.3、2.332.4 | **起不来** | 2.462.3（Java 11）→ 2.541.3（Java 17）→ 2.580.3（Java 21） |
| 2.289.3、2.303.3 | 97、98 个插件失败，升级前就是这样 | 同上 |
| 2.164.3 ～ 2.277.4 | **起不来** | 同上 |
| 2.89.4 ～ 2.150.3 | 121 到 127 个插件失败 | 2.346.3（Java 11）→ 2.541.3（Java 17）→ 2.580.3（Java 21） |
| 2.60.3、2.73.3 | 能起来，11 到 12 个插件部分加载 | 同上 |

按使用统计算，起不来的 12 条线上有 8.6% 的 controller，能起来但插件有问题的 15 条线上有 9.7%。

只装 100 个插件时情况好一些：每条线都能起来，从 2.361.4 起全部加载。2.346.3 和更老的 21 条线，仍然每条都有插件失败或部分加载。

每条线的完整结果在 [keelinfra.io/jenkins/upgrade-matrix][matrix]，原始数据是一份 [matrix.json][json]。

## 这一版会坏什么

### 1. 2.346.3 或更老：拆分插件不在 war 里了

这些年从核心里拆出去的插件，比如 Instance Identity、SSH server、JAXB、Trilead API，以前一直随 `jenkins.war` 自带一份。老 controller 升级时缺哪个，Jenkins 就从 war 里装上。2.580.1 是第一个不带它们的 LTS。

[官方升级指南][guide]说，只要能连上 update center，Jenkins 会自己把缺的插件装好，只有离线的实例受影响。我跑出来不是这样。联网重跑了 2.346.3 和 2.277.4 这两条线，Jenkins 没有下载任何拆分插件，照样起不来。日志和原因我在[上一篇][prev]里写过，这里不重复。

启动前手工放几个文件进 `$JENKINS_HOME/plugins`，能把 Jenkins 救起来：`instance-identity`、新版 `bouncycastle-api`，2.176.4 或更老的还要加 `trilead-api` 1.0.4。我在 21 条线上都试了，19 条能起来，没有插件失败。但每条线还有 2 到 10 个插件只是部分加载，2.249.3 或更老的包括 Mailer 和 Email Extension 的配置。

所以这招只适合救急。要正经升级，还是按上表分步走。

### 2. 2.361.4 到 2.426.3：能起来，但有配置悄悄丢了

核心在 2.489 去掉了 commons-compress 这个库。这几条线上的 NodeJS、Docker、Dependency-Check 插件还要用它，所以只换核心以后，它们加载了，但少了东西：

- **Docker 插件的 SSH connector**：第一次启动时，Jenkins 读不出 Docker agent 模板里的 SSH connector，就换成了 JNLP，并且把结果存回了 `config.xml`。没人点过保存，“管理旧数据”里也看不到。之后再更新插件，原来的设置也回不来，只能从备份里找。
- **NodeJS 自动安装**：安装器没了，任务报 `Couldn't find any executable`。更新插件以后能恢复，但如果在那之前保存过工具配置，这段配置就没了。
- **Dependency-Check 自动安装**：安装器同样没了，影响到 2.414.3。

办法是先换插件，再启动新核心。我在 2.426.3 上停掉 Jenkins，把 2.580.3 对应的插件版本放进 `plugins` 目录，然后才启动 2.580.3，三样配置都还在，NodeJS 的任务也过了。

麻烦在于修好的插件版本大多要求更新的核心，在老 controller 的界面上装不了，只能停机时换文件。动手之前先备份 `JENKINS_HOME`。

### 3. 2.462.3 或更老：LDAP 登录全挂

这一条表格里看不出来。2.440.3 到 2.462.3 在表里是“全部加载”，但我配上 LDAP 真登录了一次：只换核心以后，密码输对了也是报错页面。从 2.263.4 到 2.462.3 试了 10 条线，全部这样。2.479.3 或更新的没事。

原因是核心在 2.475 换成了 Spring 6，老的 LDAP 插件自带的库调用了已经删掉的方法。[2.479 的升级指南][guide479]里写了，LDAP 插件要和核心一起升。

同样是先换插件再启动就没事：把当前的 LDAP 插件连同它的依赖提前放进去，从 2.346.3、2.426.3、2.462.3 升上来都能正常登录。

### 4. 2.580 自己的变化

- **默认不再反序列化 `Object` 类型的字段。** 这是为了堵一类反序列化漏洞。用了还没适配的插件，日志里会提示某个字段被拦截，对应的配置读不出来。先更新插件，实在更新不了，[官方说明][object]里有临时放行的系统属性。
- **2.580.2 修了 15 个安全漏洞**，13 个高危，2 个中危，详见 [2026-10-28 安全公告][adv]。还在 2.580.1 上的尽快升。其中几处修复收紧了反序列化检查，公告里也给了临时开关。
- **2.580.3 只更新了依赖**，核心没有安全修复。但[同一天的插件安全公告][adv2]修了 Pipeline: Groovy 和 Script Security 的沙箱绕过，都是高危，所以换完核心记得更新插件。
- 从 1.577 或更早（2014 年）直接升级的，JUnit、Mailer、Matrix Authorization Strategy、Matrix Project 和 OWASP Markup Formatter 也不再自带，要先装好这 5 个插件再启动新版本。

## 升级前的检查清单

1. 备份 `$JENKINS_HOME`，至少包括 `config.xml`、`jobs/`、`plugins/`、`secrets/`。
2. 确认 controller 和所有 agent 都能跑 Java 21 或 25。
3. 看看这台 controller 现在是哪个版本，对照上表决定要不要分步：

   ```sh
   cat "$JENKINS_HOME/jenkins.install.InstallUtil.lastExecVersion"
   ```

4. 用 LDAP 登录的，或者用了 Docker、NodeJS、Dependency-Check 插件的，先换插件再启动新核心。
5. 先在副本上演练一遍，再动真正的 controller。想用自己的配置演练，可以用 `jenkins-upgrade plan` 生成路线，再用 `jenkins-upgrade dry-run` 在 Docker 里跑一遍。

## 这份记录的局限

- 测试用的 controller 是按装机量拼出来的，没有 job、凭据和 agent。“全部加载”不代表插件配上以后能用，真配上去测过的只有上面四个：LDAP、Docker、NodeJS 和 Dependency-Check。
- 整张表是不联网跑的。联网只重跑了 2.346.3 和 2.277.4 两条线。
- 2.289.3 和 2.303.3 在升级之前就有将近 100 个插件起不来，不算升级带来的问题。
- 我自己也数错过。12 月 22 日之前，我在数据页上写的是“从 2.401.3 起只换核心没问题”和“放三个文件就全部加载”。这两句都不对，工具漏数了一种部分加载的情况。重新数过以后，界线改成了 2.440.3。

下一篇写 2.592。上游计划在 2027 年 1 月 6 日[发布 2.592.1][next]。

[tool]: https://github.com/keelinfra/jenkins-upgrade
[matrix]: https://keelinfra.io/jenkins/upgrade-matrix/
[json]: https://keelinfra.io/jenkins/upgrade-matrix/2.580.3/matrix.json
[guide]: https://www.jenkins.io/doc/upgrade-guide/2.580/
[guide479]: https://www.jenkins.io/doc/upgrade-guide/2.479/
[prev]: /zh-cn/posts/2026/jenkins-2-580-old-upgrade/
[object]: https://www.jenkins.io/doc/developer/persistence/xstream-object-fields/
[adv]: https://www.jenkins.io/security/advisory/2026-10-28/
[adv2]: https://www.jenkins.io/security/advisory/2026-11-25/
[next]: https://github.com/jenkins-infra/release/issues/1006

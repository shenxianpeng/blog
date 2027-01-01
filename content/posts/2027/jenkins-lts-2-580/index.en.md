---
title: "Jenkins 2.580 LTS Upgrade Notes: What Breaks Coming From an Older Version"
summary: |
  Starting with 2.580, I upgrade old controllers to every new Jenkins LTS line in a rehearsal and write down what breaks. This is the first entry: 38 older LTS lines upgraded to 2.580.3, which ones can just replace the core, which ones do not start, and which ones look fine but lose settings.
tags:
  - Jenkins
  - Troubleshooting
  - DevOps
authors:
  - shenxianpeng
date: 2027-01-01
series: ["Jenkins LTS Upgrade Notes"]
series_order: 1
---

Jenkins ships a new LTS line about every 12 weeks, and each one comes with an official upgrade guide that says what changed in that release. I care more about a different question: what breaks when I upgrade from the version I run today?

So starting with the 2.580 line, every time a new LTS comes out I upgrade old versions to it in a rehearsal and write up the result. No line skipped. This is the first entry.

The 2.580 line had three releases: 2.580.1 (2026-09-30), 2.580.2 (2026-10-28) and 2.580.3 (2026-11-25). Everything below was rehearsed against 2.580.3.

## The short version

- 2.580 runs on Java 21 or Java 25 only, on the controller and on the agents.
- On **2.479.3 or newer**: change Java, replace the core, update your plugins. That is all.
- On **2.440.3 to 2.462.3**: replacing only the core loads all of the 300 most installed plugins. But if you log in through LDAP, nobody can log in afterwards.
- On **2.361.4 to 2.426.3**: Jenkins starts and no plugin fails, but a few plugins lose features, and saved settings can go with them.
- On **2.346.3 or older**: do not just replace the war. From 12 of these 21 lines Jenkins does not start at all.
- From every line, going to 2.580.3 in steps ends with every plugin loaded.

## How I tested

- **Starting points:** the last release of each of 38 LTS lines, from 2.60.3 to 2.568.3. In the Jenkins usage statistics for March 2026 they cover 79.1% of the 234,780 controllers that report usage.
- **Plugins:** the 100 and the 300 plugins most installed on each line, each at the newest release that line can load.
- **Three runs per line:** start it as it is, to make sure the starting point is healthy; replace only the core with 2.580.3 and leave the plugins alone; follow the stepped path, with the plugin versions that belong to each stop.
- Everything ran in the official Docker images without network access, and Jenkins started as an upgrade from the previous version. One full round is 328 Jenkins starts.

A plugin "fails" when Jenkins does not load it. It "loads partly" when the plugin loads but some of its extensions do not, so the feature behind them is gone.

The tool behind these runs is [jenkins-upgrade][tool], which I wrote. It is open source.

## What happens from your version

These are the results with 300 plugins.

| Your version | Replacing only the core with 2.580.3 | Path that worked in the rehearsal |
|---|---|---|
| 2.479.3 to 2.568.3 | all plugins load | straight to 2.580.3 (Java 21) |
| 2.440.3 to 2.462.3 | all plugins load | 2.541.3 (Java 17) → 2.580.3 (Java 21) |
| 2.401.3 to 2.426.3 | starts, 2 to 3 plugins load partly | same |
| 2.361.4 to 2.387.3 | starts, 5 plugins load partly | same |
| 2.346.3 | **does not start** | same |
| 2.319.3, 2.332.4 | **does not start** | 2.462.3 (Java 11) → 2.541.3 (Java 17) → 2.580.3 (Java 21) |
| 2.289.3, 2.303.3 | 97 and 98 plugins fail, as they did before the upgrade | same |
| 2.164.3 to 2.277.4 | **does not start** | same |
| 2.89.4 to 2.150.3 | 121 to 127 plugins fail | 2.346.3 (Java 11) → 2.541.3 (Java 17) → 2.580.3 (Java 21) |
| 2.60.3, 2.73.3 | starts, 11 to 12 plugins load partly | same |

By the usage statistics, 8.6% of controllers are on the 12 lines that do not start, and 9.7% are on the 15 lines that start with plugin problems.

With only 100 plugins it looks better: Jenkins starts from every line, and from 2.361.4 on every plugin loads. The 21 lines up to 2.346.3 still all have plugins that fail or load partly.

The full result for every line is at [keelinfra.io/jenkins/upgrade-matrix][matrix], and the raw data is one [matrix.json][json].

## What breaks in this line

### 1. 2.346.3 or older: the split-out plugins are no longer in the war

The plugins that were split out of core over the years, such as Instance Identity, SSH server, JAXB and Trilead API, used to ship inside `jenkins.war`. When an old controller was upgraded, Jenkins installed the ones it was missing from the war. 2.580.1 is the first LTS without them.

The [official upgrade guide][guide] says that Jenkins installs the missing plugins by itself as long as it can reach the update center, so only offline instances are affected. That is not what I got. I ran the 2.346.3 and 2.277.4 lines again with network access: Jenkins downloaded none of the split-out plugins and still did not start. The logs and the cause are in [my earlier post][prev], so I will not repeat them here.

Copying a few files into `$JENKINS_HOME/plugins` before the first start does get Jenkins up: `instance-identity`, a newer `bouncycastle-api`, and on 2.176.4 or older also `trilead-api` 1.0.4. I tried it on all 21 lines. Jenkins started from 19 of them and no plugin failed. But 2 to 10 plugins per line still loaded only partly, and from 2.249.3 or older that includes the settings of Mailer and Email Extension.

So this is a way to rescue a controller, not a way to upgrade one. For a real upgrade, go in steps as in the table.

### 2. 2.361.4 to 2.426.3: it starts, but settings quietly disappear

Core dropped the commons-compress library in 2.489. On these lines the NodeJS, Docker and Dependency-Check plugins still need it, so after a core-only upgrade they load, but with pieces missing:

- **The SSH connector of the Docker plugin.** On the first start Jenkins could not read the SSH connector of a Docker agent template, replaced it with JNLP, and saved the result to `config.xml`. Nobody pressed Save, and Manage Old Data did not list it. Updating the plugin afterwards does not bring the setting back. You need a backup.
- **NodeJS automatic installation.** The installer is gone and jobs fail with `Couldn't find any executable`. It comes back after a plugin update, unless the tool configuration was saved in between. Then that part of the configuration is lost.
- **Dependency-Check automatic installation.** The installer is gone here too, up to 2.414.3.

The way around it is to replace the plugins first and start the new core second. I stopped Jenkins on 2.426.3, put the plugin versions for 2.580.3 into the `plugins` directory and only then started 2.580.3. All three settings were still there, and the NodeJS job passed.

The catch is that most of the fixed plugin versions need a newer core, so the old controller will not install them from its UI. You have to swap the files while Jenkins is stopped. Back up `JENKINS_HOME` before you do.

### 3. 2.462.3 or older: nobody can log in through LDAP

The table does not show this one. 2.440.3 to 2.462.3 count as "all plugins load", but I set up LDAP and actually logged in: after a core-only upgrade, the right password gives an error page. I tried ten lines between 2.263.4 and 2.462.3 and it happened on every one. From 2.479.3 or newer it works.

The cause: core moved to Spring 6 in 2.475, and the library bundled with the old LDAP plugin calls methods that no longer exist. The [upgrade guide for 2.479][guide479] does say to upgrade the LDAP plugin together with core.

Again, plugins first: with the current LDAP plugin and its dependencies copied in before the first start, login worked coming from 2.346.3, 2.426.3 and 2.462.3.

### 4. Changes in 2.580 itself

- **`Object`-typed fields are no longer deserialized by default.** This closes a class of deserialization vulnerabilities. With a plugin that has not been adapted, the log says that a field was blocked, and that part of the configuration is not loaded. Update the plugin first. If you cannot, the [official page][object] lists system properties that allow it temporarily.
- **2.580.2 fixes 15 security vulnerabilities**, 13 rated high and 2 medium. See the [2026-10-28 security advisory][adv]. If you are still on 2.580.1, upgrade soon. Some of the fixes make deserialization stricter, and the advisory lists temporary switches for those too.
- **2.580.3 only updates dependencies.** There is no security fix in core. But the [plugin advisory from the same day][adv2] fixes sandbox bypasses in Pipeline: Groovy and Script Security, both rated high, so update your plugins after replacing the core.
- Upgrading directly from 1.577 or older (2014): JUnit, Mailer, Matrix Authorization Strategy, Matrix Project and OWASP Markup Formatter are no longer bundled either. Install these five plugins before you start the new version.

## Checklist before you upgrade

1. Back up `$JENKINS_HOME`: at least `config.xml`, `jobs/`, `plugins/` and `secrets/`.
2. Make sure the controller and every agent can run Java 21 or 25.
3. Check which version the controller is on, and use the table to decide whether to go in steps:

   ```sh
   cat "$JENKINS_HOME/jenkins.install.InstallUtil.lastExecVersion"
   ```

4. If you log in through LDAP, or use the Docker, NodeJS or Dependency-Check plugins, replace the plugins before you start the new core.
5. Rehearse on a copy before you touch the real controller. To rehearse with your own configuration, `jenkins-upgrade plan` works out the path and `jenkins-upgrade dry-run` runs it in Docker.

## Limits of these notes

- The controllers are synthetic: popular plugins, but no jobs, credentials or agents. "All plugins load" does not mean that a plugin works once it is configured. I only configured and tested the four above: LDAP, Docker, NodeJS and Dependency-Check.
- The whole table was rehearsed without network. With network I only repeated the 2.346.3 and 2.277.4 lines.
- 2.289.3 and 2.303.3 already have close to 100 plugins down before the upgrade. That is not caused by the upgrade.
- I got the counting wrong once myself. Until December 22, the data page said that replacing only the core was fine from 2.401.3 on, and that three files were enough for every plugin to load. Both were wrong: the tool missed one way in which a plugin loads partly. After the recount the line moved to 2.440.3.

The next entry is 2.592. Upstream plans to [release 2.592.1][next] on January 6, 2027.

[tool]: https://github.com/keelinfra/jenkins-upgrade
[matrix]: https://keelinfra.io/jenkins/upgrade-matrix/
[json]: https://keelinfra.io/jenkins/upgrade-matrix/2.580.3/matrix.json
[guide]: https://www.jenkins.io/doc/upgrade-guide/2.580/
[guide479]: https://www.jenkins.io/doc/upgrade-guide/2.479/
[prev]: /posts/2026/jenkins-2-580-old-upgrade/
[object]: https://www.jenkins.io/doc/developer/persistence/xstream-object-fields/
[adv]: https://www.jenkins.io/security/advisory/2026-10-28/
[adv2]: https://www.jenkins.io/security/advisory/2026-11-25/
[next]: https://github.com/jenkins-infra/release/issues/1006

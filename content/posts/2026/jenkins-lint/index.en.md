---
title: Jenkins Finally Has Its Own zizmor
summary: |
  Dockerfiles have hadolint and GitHub Actions has zizmor, but Jenkinsfiles never had a tool that checks syntax and security without running Jenkins. jenkins-lint 2.x, rewritten in Rust, checks syntax, Declarative structure and six kinds of security problems offline, and since 2.2 it checks step parameters offline too.
tags:
  - Jenkins
  - Pipeline
  - Security
  - Open Source
authors:
  - shenxianpeng
date: 2026-12-01
---

I scanned 17,470 public Jenkinsfiles and shared library files on GitHub. 2,105 of them have a high-severity problem, and 1,460 put a secret straight into a shell command.

The secret itself isn't written in the file. But once the build runs, it sits in the process arguments, where anyone who runs `ps` can read it.

Those numbers come from jenkins-lint. Version 2.2.0 came out on December 1, and I think I can finally say it: Jenkins has its own zizmor.

![jenkins-lint checks a Jenkinsfile: it reports a syntax error and security findings, previews the fixes and applies them](demo.gif)

## Everyone else had one

If you write Dockerfiles, you probably know [hadolint](https://github.com/hadolint/hadolint). It never builds the image. It reads the Dockerfile and tells you which line didn't pin a version and which `RUN` is wrong. (I once [packaged it for PyPI](/posts/2026/hadolint-pre-commit/), so yes, I'm a fan.)

If you write GitHub Actions, you've likely heard of [zizmor](https://github.com/zizmorcore/zizmor) in the last couple of years. It looks for security problems in workflows, such as a pull request title or branch name, which outsiders control, put straight into `run:`. When Ultralytics was compromised in December 2024, [the way in was a branch name injection](https://snyk.io/blog/ultralytics-ai-pwn-request-supply-chain-attack/).

And Jenkinsfiles?

To check one, you sent it to a Jenkins controller and used the built-in Pipeline Linter. No Jenkins, no check.

Security got even less attention. Jenkins only warns, in the build log after the build has started, that a secret was passed using Groovy string interpolation. By then the secret has already been passed. (It's like being told the car door is open after you've left the driveway.)

I looked around for a maintained tool that checks Jenkinsfiles offline, didn't find one, and wrote it.

## From jenkinsfilelint to jenkins-lint

It started as jenkinsfilelint, first released in November 2025: a pre-commit hook that sent your files to your Jenkins for validation. In June this year it [moved into the Jenkins organization](/posts/2026/jenkinsfilelint/).

1.6.0 on November 18 added an offline mode, and 1.7.0 on November 20 added security checks. On November 27 the project was renamed jenkins-lint, and 2.0 rewrote it in Rust as one binary.

From 1.6.0 to 2.2.0 there were 8 releases in two weeks. (More often than the Jenkins weekly.)

Installing it is two lines:

```bash
pip install jenkins-lint
jenkins-lint .
```

No Jenkins, no Docker, no JVM. `pip` installs a prebuilt binary for Linux, macOS and Windows. Without Python, you can [download the binary or use the Docker image](https://jenkinsci.github.io/jenkins-lint/install/).

## Security checks

This part is zizmor's idea, brought to Jenkins. Every run checks for:

| Rule | Finds |
|---|---|
| `script-injection` | A pull request title, branch name, webhook payload or build parameter interpolated into a shell step |
| `secret-interpolation` | A secret interpolated into a shell step |
| `controller-execution` | Steps that run on the Jenkins controller |
| `unpinned-library` | A shared library loaded from a branch, like `@Library('lib@main')` |
| `unpinned-image` | An image without a tag, or with `latest` (pedantic also reports a tag without a digest) |
| `unrestricted-input` | An `input` that any user may approve (shown with `--persona pedantic`) |

The most common case in Jenkins looks like this:

```groovy
sh "npm publish --token ${TOKEN}"
```

The double quotes make Groovy put `TOKEN` into the script before the shell sees it. jenkins-lint points it out:

```console
high[secret-interpolation]: TOKEN is a secret, and Groovy interpolates it into the sh script: the process arguments show it, and shell metacharacters in it run. Use single quotes, as in sh '... "$TOKEN" ...', so that the shell reads it from the environment.
  --> Jenkinsfile:13:45
   |
13 |                     sh "npm publish --token ${TOKEN}"
   |                                             ^^^^^^^^
```

When the value goes through a variable first, it follows it and shows where it was read:

```console
high[script-injection]: CHANGE_BRANCH is the name of the pull request's branch, and Groovy puts it into branch and interpolates that into the sh script: ...
 --> Jenkinsfile:8:38
  |
7 |                     def branch = "${env.CHANGE_BRANCH}"
  |                                   -------------------- CHANGE_BRANCH is read here, into branch
8 |                     sh "git checkout ${branch}"
  |                                      ^^^^^^^^^
```

This is the same kind of problem as Ultralytics. Whoever opens the pull request picks the branch name, and they can pick anything.

Some findings can be fixed automatically, the way ruff does it. `--diff` shows what would change, and `--fix --unsafe-fixes` changes it:

```diff
-                    sh "npm publish --token ${TOKEN}"
+                    sh 'npm publish --token "$TOKEN"'
```

These fixes can change what a pipeline does, so they're marked unsafe and only made when you ask.

## Syntax checks, compared with Jenkins

The worst thing an offline checker can do is say your file is wrong when Jenkins says it's fine.

So the errors use Jenkins's own wording where it has one. For example, `always` misspelled as `alway` in `post`:

```console
error: Invalid condition "alway" - valid conditions are [always, changed, fixed, regression, aborted, success, unsuccessful, unstable, failure, notBuilt, cleanup]
  --> Jenkinsfile:19:9
   |
19 |         alway {
   |         ^
```

How close is it? Two sets of numbers:

- On the test files of Jenkins's own validator, it passes all 287 valid files and catches all 90 invalid ones that don't depend on plugins.
- In November I compared it with Jenkins on 17,373 public Jenkinsfiles, one by one. No false errors. On 11 files it's stricter than Jenkins on purpose, such as a file with two `pipeline` blocks. It missed 6. The [full results](https://github.com/jenkinsci/jenkins-lint/tree/main/corpus#results) are in the repository.

As for speed: 17,470 files, 3.8 million lines, 13 seconds on one core. (Jenkins is probably still starting up.)

## 2.2: step parameters, offline

The offline check always had one gap. Step names and parameters depend on which plugins you have, and it didn't know.

A typo like `junit testResultz: '...'` only showed up when the build ran.

2.2.0 adds two ways to check them, neither of which connects to Jenkins:

- `--plugins plugins.txt`: give it your plugin list. It has a built-in catalog of every plugin's steps, from the Pipeline Steps Reference, updated every week.
- `--steps jenkins-steps.json`: an administrator runs an export script once in the Script Console, and you get the steps your Jenkins actually has.

```console
$ jenkins-lint --steps jenkins-steps.json Jenkinsfile
error[invalid-step-parameter]: Invalid parameter "testResultz", did you mean "testResults"?
 --> Jenkinsfile:7:23
  |
7 |                 junit testResultz: 'build/test-results/*.xml'
  |                       ^
```

`--plugins` uses the latest version of each plugin, which may not match yours, so what it finds is only a warning. For exact results, use `--steps`.

For more still, `--remote` sends the files that pass offline to your own Jenkins.

## Old repositories too

A repository with years of Pipelines may report hundreds of problems on the first run. (Don't panic. Everyone's does.)

You don't have to fix them all at once. Record a baseline first:

```bash
jenkins-lint --write-baseline .
git add .jenkins-lint-baseline.json
```

From then on, only new findings fail the check. Syntax and structure errors never go into the baseline, so those still need fixing.

## Run it anywhere

pre-commit:

```yaml
repos:
  - repo: https://github.com/jenkinsci/jenkins-lint
    rev: v2.2.0
    hooks:
      - id: jenkins-lint
```

GitHub Actions, with findings on the lines of the pull request:

```yaml
- run: pipx run jenkins-lint --output-format github .
```

Or in Jenkins, checking its own Jenkinsfiles:

```groovy
pipeline {
    agent {
        docker { image 'ghcr.io/jenkinsci/jenkins-lint:2' }
    }
    stages {
        stage('Lint') {
            steps {
                sh 'jenkins-lint .'
            }
        }
    }
}
```

`--output-format sarif` works with GitHub code scanning, and with the Warnings Next Generation plugin in Jenkins.

By the way, since 2.2.0 jenkins-lint's own GitHub Actions workflows are checked by zizmor. (Out of respect, and a little fear of what it would find.)

## What it can't do yet

The offline check doesn't know the agent types and tools that plugins provide. For those you need `--remote`.

It doesn't look closely at Java written inside `class` bodies, which is where most of the 6 missed errors were.

The security rules can be wrong too. If one is, `// jenkins-lint: ignore[rule]` turns off that one finding, and please [open an issue](https://github.com/jenkinsci/jenkins-lint/issues) to tell me.

There is a longer introduction on the [jenkins.io blog](https://www.jenkins.io/blog/2026/11/30/jenkins-lint/), and the docs are at [jenkinsci.github.io/jenkins-lint](https://jenkinsci.github.io/jenkins-lint/).

Go run `jenkins-lint .` and see how many highs your Jenkinsfiles have.

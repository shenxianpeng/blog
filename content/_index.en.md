---
title: "Keep software shipping."
heroRole: "Build & release engineer since 2009 · Europe"
heroLead: "The checks that run between a commit and a release, whether a person or an AI agent wrote the code."
heroButtons:
  - label: "See the projects"
    url: "/portfolio/"
  - label: "Read the blog"
    url: "/posts/"
    style: "outline"
heroAlso:
  label: "From commit to release"
  stages:
    - stage: "commit"
      note: "Commit message, branch name and AI-attribution policy"
      links:
        - label: "commit-check"
          url: "https://commit-check.com/"
        - label: "Conventional Branch"
          url: "https://conventionalbranch.org/"
    - stage: "review"
      note: "clang-format and clang-tidy on every pull request"
      links:
        - label: "cpp-linter"
          url: "https://cpp-linter.github.io/"
          tag: "flagship"
    - stage: "build"
      note: "Offline Jenkinsfile checks; AI diagnosis of build failures"
      links:
        - label: "jenkins-lint"
          url: "https://github.com/jenkinsci/jenkins-lint"
        - label: "explain-error"
          url: "https://github.com/jenkinsci/explain-error-plugin"
    - stage: "release"
      note: "Static clang-format and clang-tidy for every LLVM version"
      links:
        - label: "clang-tools-static-binaries"
          url: "https://github.com/cpp-linter/clang-tools-static-binaries"
proof:
  stats:
    - value: "500,000+"
      label: "downloads of the clang-tools static binaries"
    - value: "1,000+"
      label: "GitHub repositories depend on cpp-linter"
    - value: "90,000+"
      label: "PyPI downloads of commit-check a month"
    - value: "Jenkins org"
      label: "member, two projects under jenkinsci"
  usersLabel: "cpp-linter is used by projects from"
  users: ["AWS", "Apache", "Samsung", "Qualcomm", "Bloomberg", "LLNL", "Nextcloud"]
flagship:
  label: "cpp-linter"
  title: "Lint every pull request."
  text: "clang-format and clang-tidy on each PR, as a GitHub Action, a pre-commit hook and a Python package. Fixes arrive as review suggestions you can commit in one click."
  chips: ["thread comment", "PR review suggestions", "step summary", "auto-fix"]
  chipActive: "PR review suggestions"
  links:
    - label: "Documentation"
      url: "https://cpp-linter.github.io/"
    - label: "GitHub"
      url: "https://github.com/cpp-linter"
  demo: "cpp-linter-review"
  demoLabel: "cpp-linter on a GitHub pull request: a clang-format suggestion from github-actions on src/demo.hpp that puts a constructor's initialiser list on separate lines, with a Commit suggestion button under it, and the cpp-linter check passing."
features:
  - label: "commit-check"
    title: "Commit policy as code."
    text: "Commit messages, branch names, authors, sign-offs, tags, files and AI attribution, checked from one config file. In CI, as a pre-commit hook, or by an AI agent reading its JSON output."
    chips: ["GitHub Action", "pre-commit hook", "--format json", "AI attribution"]
    chipActive: "--format json"
    links:
      - label: "commit-check.com"
        url: "https://commit-check.com/"
      - label: "GitHub"
        url: "https://github.com/commit-check/commit-check"
    demo: "commit-check"
    demoLabel: "A terminal: the commit message \"Fix: add streaming support\" is piped to commit-check with --format json. The failing entry of the output's checks array has rule CC001, status fail, and the suggestion to use \"fix: add streaming support\"."
    flip: true
  - label: "jenkins-lint"
    title: "Lint Jenkinsfiles without a Jenkins."
    text: "hadolint for Dockerfiles, zizmor for GitHub Actions, and jenkins-lint for Jenkinsfiles. It checks syntax, Declarative Pipeline structure and security offline, with no Jenkins controller. A pull request title interpolated into sh is caught before the commit lands. One small Rust binary, part of the Jenkins project."
    chips: ["syntax", "Declarative Pipeline", "security", "--fix"]
    chipActive: "security"
    links:
      - label: "Documentation"
        url: "https://jenkinsci.github.io/jenkins-lint/"
      - label: "GitHub"
        url: "https://github.com/jenkinsci/jenkins-lint"
    demo: "jenkins-lint"
    demoLabel: "Terminal: jenkins-lint run in a repository reports one high finding, script-injection: line 6 of the Jenkinsfile interpolates CHANGE_TITLE, the pull request title, into an sh step with Groovy. The last line reads 1 finding (1 high)."
products:
  title: "Infrastructure you own."
  text: "Jenkins agents for Java 8 build hosts, and Mac backups to your own storage."
  also: "Also: [keelapps](https://keelapps.app), admin apps for Jira and Confluence Cloud, on the Atlassian Marketplace."
  items:
    - name: "keelinfra"
      label: "Free · Open source · Support plans"
      text: "Agent8 keeps AIX, Solaris and HP-UX build hosts on a current Jenkins as ordinary agents."
      url: "https://keelinfra.io/jenkins/"
      preview: "agent8"
      style: "card"
      tone: "dark"
    - name: "Keelhaven"
      label: "Free · Open source · macOS 14+"
      text: "Mac backup to storage you own. A menu bar app over restic; files are encrypted before they leave your Mac."
      url: "https://keelhaven.app"
      preview: "keelhaven"
      style: "card"
  moreLabel: "Learn more"
writing:
  title: "Writing."
  text: "Since 2017, in Chinese and English."
sponsor:
  text: "If one of these tools saves you time, sponsoring keeps it maintained."
  label: "Sponsor on GitHub"
  url: "https://github.com/sponsors/shenxianpeng"
---

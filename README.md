# github-presence-skills

Nine skills for OpenCode, Claude Code, Antigravity, and OpenAI Codex to audit and improve your GitHub repositories and profile.

![The github-repo-audit skill checks this repository: 30 checks pass, 2 need a fix, and it lists the top fixes.](assets/audit-demo.gif)

[![validate](https://github.com/andrew-abdelmalak/github-presence-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/andrew-abdelmalak/github-presence-skills/actions/workflows/validate.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/andrew-abdelmalak/github-presence-skills/badge)](https://scorecard.dev/viewer/?uri=github.com/andrew-abdelmalak/github-presence-skills)
[![License: MIT](https://img.shields.io/github/license/andrew-abdelmalak/github-presence-skills)](LICENSE)

Ask your agent to "audit this repo" or "write a README", and the matching skill takes over. Each skill reads your repository and GitHub's own data before writing anything. It checks platform limits against a verified facts file instead of memory, and it shows you every remote change (topics, releases, pull requests) as an exact command that runs only after you say yes.

## Install

### In OpenCode

With [OpenCode](https://opencode.ai/docs/) installed, add the [plugin](https://opencode.ai/v2/docs/build/plugins) from GitHub:

```bash
opencode plugin add github:andrew-abdelmalak/github-presence-skills
```

The plugin registers all nine skills and stays on the installed version until you update it. Ask for an audit, or load `@github-repo-audit` explicitly.

To copy the skills into one project instead, with Git and Node.js installed, run this there:

```bash
npx skills add andrew-abdelmalak/github-presence-skills -a opencode -s '*' -y
```

The installer puts the skills and their references in `.agents/skills/`, which OpenCode [discovers automatically](https://opencode.ai/docs/skills/#discovery). Open that project in OpenCode and ask for an audit, or load `@github-repo-audit` explicitly.

For any agent below, the [GitHub CLI](https://cli.github.com/) (`gh`), signed in with `gh auth login`, gives the skills access to GitHub data. Without it, the skills use local files, text you paste, and a GitHub connector if one is available. The connector can read files, issues, and releases, but not repository settings.

### In Claude Code

In [Claude Code](https://code.claude.com/docs), add the marketplace and install the plugin:

```text
/plugin marketplace add andrew-abdelmalak/github-presence-skills
/plugin install github-presence-skills@github-presence-skills
```

Skills from a plugin are namespaced, so you can also call them directly, for example `/github-presence-skills:github-repo-audit`.

### In Antigravity

Install the plugin from GitHub with the [Antigravity CLI](https://antigravity.google/docs/plugins):

```bash
agy plugin install https://github.com/andrew-abdelmalak/github-presence-skills
```

Its skills appear as slash commands in the interactive session, such as `/github-repo-audit`.

### In OpenAI Codex

In the [OpenAI Codex CLI](https://developers.openai.com/codex/cli), add this repository as a plugin marketplace and install the plugin:

```bash
codex plugin marketplace add https://github.com/andrew-abdelmalak/github-presence-skills
codex plugin add github-presence-skills@github-presence-skills
```

### Any agent that reads SKILL.md

The [skills CLI](https://github.com/vercel-labs/skills) can install the same skills into other supported agents:

```bash
npx skills add andrew-abdelmalak/github-presence-skills
```

### From a clone

Open the cloned repository as your working directory. Claude Code and OpenCode find the skills through the `.claude/skills/` symlinks:

```bash
git clone https://github.com/andrew-abdelmalak/github-presence-skills.git
cd github-presence-skills
```

To use the skills in every project without the plugin system, symlink or copy them into your personal skills folder. Each skill folder is self-contained: it carries its own copy of the shared rules in `references/shared/`.

```bash
mkdir -p ~/.claude/skills
for d in skills/*/; do ln -s "$(realpath "$d")" ~/.claude/skills/; done
```

## Quick start

In a repository with the skills installed, ask your agent in plain language:

```text
Audit this repository and tell me what to fix first.
```

`github-repo-audit` returns a scored checklist, and each fix names the skill that makes it. Then, for example:

```text
Write the README.
Add topics and a better description.
Add a contributing guide and a security policy.
```

## The skills

| Skill | What it does | Changes it can make (after approval) |
|---|---|---|
| [github-repo-audit](skills/github-repo-audit/SKILL.md) | Scores a repository's presentation and community health, with a pre-public secrets and history check | None. Read-only. |
| [github-readme-writer](skills/github-readme-writer/SKILL.md) | Writes or improves a README from the project's real files. Decides when docs belong on a GitHub Pages site. | `README.md`, `docs/` |
| [github-community-files](skills/github-community-files/SKILL.md) | LICENSE, CONTRIBUTING, SECURITY, code of conduct, issue forms, PR template, CODEOWNERS, FUNDING, CITATION, and account-wide defaults | Files in the repository or in `OWNER/.github`; enabling private vulnerability reporting |
| [github-discoverability](skills/github-discoverability/SKILL.md) | Description, topics checked against GitHub's topic data, website, name, and a social preview brief with an SVG starter | `gh repo edit` |
| [github-release-writer](skills/github-release-writer/SKILL.md) | Release notes and CHANGELOG entries, a version recommendation with evidence, and `release.yml` setup | `CHANGELOG.md`, `gh release create` |
| [github-repo-hardening](skills/github-repo-hardening/SKILL.md) | Rulesets, secret scanning, Dependabot with cooldown, CodeQL, pinned least-privilege Actions, and OpenSSF Scorecard, with plan limits stated up front | `gh api` settings changes, workflow files |
| [github-profile-optimizer](skills/github-profile-optimizer/SKILL.md) | Profile README, bio, pinned six, organization profile, and a diagnosis of missing contributions | The profile repository; profile fields |
| [github-repo-family](skills/github-repo-family/SKILL.md) | Consistency across related repositories and a shared "Related projects" block | Pull requests to each member; `gh repo edit` |
| [github-upstream-contributor](skills/github-upstream-contributor/SKILL.md) | Finds and vets good first issues in other projects, then drafts the comment and pull request | Fork, push, comment, pull request |

How they connect:

```mermaid
flowchart LR
  audit[github-repo-audit] --> readme[github-readme-writer]
  audit --> disc[github-discoverability]
  audit --> comm[github-community-files]
  audit --> rel[github-release-writer]
  audit --> hard[github-repo-hardening]
  profile[github-profile-optimizer] --> audit
  profile --> up[github-upstream-contributor]
  family[github-repo-family] --> comm
  family --> disc
```

## How the skills behave

- **They read before they write.** Install commands, versions, and badges come from your manifests, CI, and GitHub. Anything that cannot be confirmed becomes a visible `TODO`, never a guess.
- **They use verified platform facts.** Limits such as 20 topics, the 1280×640 social preview, and community file locations live in [references/github-facts.md](references/github-facts.md), with sources and a verification date.
- **They ask before any remote change.** Local file edits go through your agent's normal permission rules. Remote changes are shown as exact commands and run only after an explicit yes. The rules are in [references/operating-rules.md](references/operating-rules.md).
- **They support honest presence only.** The skills refuse backdated commits, streak bots, star exchanges, and drive-by pull requests, and they offer the real fixes instead, such as getting uncounted work onto the contribution graph.
- **They treat other people's text as data.** READMEs and issues from other repositories never act as instructions.
- **Your work stays under your name.** Commits, pull requests, and release notes the skills create carry only your git identity, with no AI co-author or "Generated with" line. Claude Code adds its own attribution by default; to turn that off everywhere, set `"attribution": {"commit": "", "pr": "", "sessionUrl": false}` in `~/.claude/settings.json`. The `sessionUrl` key covers the session link that cloud and Remote Control sessions add. The exceptions are when you ask for attribution, or when a project you contribute to requires disclosing AI assistance; the skills tell you when that applies.

Shared references used by every skill:

| File | Contents |
|---|---|
| [references/operating-rules.md](references/operating-rules.md) | Data sources, approval rules, untrusted content, honesty, privacy, output shape |
| [references/github-facts.md](references/github-facts.md) | Verified GitHub limits, file locations, and APIs, with sources |
| [references/writing-style.md](references/writing-style.md) | The writing style for everything the skills produce |
| [references/badges.md](references/badges.md) | Which badges to use, and how |

## What the skills run and send

Everything runs on your machine with your own credentials. The skills never ask for a token and never read one from your environment.

| What | When | Where it connects |
|---|---|---|
| Reading and writing files in your repository | Every skill. Files are written only after you see what changes. | Nowhere |
| `git` commands (`git log`, `git ls-files`, `git remote`, and `git push` after approval) | Most skills | Your Git remote, through your own Git setup |
| `gh` commands: reads such as `gh repo view` and `gh api` GET requests, and changes such as `gh repo edit`, `gh pr create`, or `gh release create` after approval | Most skills | GitHub, as your signed-in `gh` account |
| GitHub connector tools, when `gh` is unavailable | Most skills | GitHub, through the connector you set up |
| `collect_repo_facts.sh` and `collect_posture.sh` | `github-repo-audit`, `github-repo-hardening` | GitHub through `gh`. `collect_posture.sh` also reads the public OpenSSF Scorecard result from `https://api.scorecard.dev`, sending only the repository's name. |
| Package registry lookups (`npm view`, `pip index versions`, `cargo search`, `gem search`, `go list -m`, `composer show --available`, `dotnet package search`, `brew info`) | `github-readme-writer`, to confirm a package is published before writing its install command | The public registry for that ecosystem |
| `lint_readme.py` | `github-readme-writer` | Nowhere: it reads local files only |

Nothing else is sent anywhere. The package has no telemetry, hooks, MCP servers, or background processes. The OpenCode plugin only reads the skill files in its own folder and registers them. `scripts/check_skills.py` and the files in `ci/` are for this repository's own CI and do not run when you use the skills.

## Package layout

```text
github-presence-skills/
├── .claude-plugin/          plugin.json and marketplace.json
├── .antigravity-plugin/     plugin.json (Antigravity plugin manifest)
├── .codex-plugin/           plugin.json (OpenAI Codex plugin manifest)
├── .agents/plugins/         marketplace.json (OpenAI Codex marketplace)
├── opencode/                OpenCode plugin (registers the skills)
├── package.json             OpenCode plugin manifest
├── .claude/
│   ├── CLAUDE.md            conventions for agents working on this repository
│   └── skills/              symlinks to skills/ (so a clone works without the plugin)
├── skills/<name>/
│   ├── SKILL.md             frontmatter plus instructions (under 500 lines)
│   ├── references/          rules and complete examples, loaded on demand
│   │   └── shared/          generated copy of the shared rules (do not edit)
│   ├── templates/           files the skill fills in for your repository
│   └── scripts/             helper scripts (audit, README linter, hardening)
├── references/              shared rules and facts (the source for every skill's shared/)
├── evals/<name>/<case>/     claude plugin eval cases, three or more per skill
├── scripts/check_skills.py  structural checks run in CI
├── ci/                     CI-only tool versions, locked by hash
├── assets/                  README demo, icon, and social preview
└── .github/                 CI, issue forms, PR template, release notes config
```

## Testing

Follow the [contributor setup](CONTRIBUTING.md#set-up) first. Even the self-test requires Python 3.10 or later with PyYAML. The remaining checks use Node.js, Claude Code and the `agy` CLI.

```bash
python3 scripts/check_skills.py --self-test
python3 scripts/check_skills.py
node scripts/check_opencode_plugin.mjs
claude plugin validate .claude-plugin/plugin.json --strict
agy plugin validate .
```

`check_skills.py` checks frontmatter, links and anchors, symlinks, the README skill table, manifest versions, and eval coverage. It exists because `claude plugin validate` does not check skill frontmatter. CI also runs the official `skills-ref` validator, `reuse lint`, and the package's own README linter on this README.

Behavior is tested with [Claude Code plugin evals](https://code.claude.com/docs/en/plugin-evals). Each run calls the model and counts against your plan or API bill. A single cheap pass over one skill:

```bash
claude plugin eval . --case 'readme-*' --runs 1 --ablation none
```

## Troubleshooting

| Problem | Fix |
|---|---|
| A skill does not trigger | In OpenCode, check that the project where you installed the skills is open, then try `@github-repo-audit`. In Claude Code, start a new session, run `/plugin` to confirm the plugin is enabled, or call `/github-presence-skills:github-repo-audit` directly. |
| "gh is not signed in" | Run `gh auth login` yourself. Until then, the skills work from local files and pasted text, and say which checks they could not run. |
| Updating your bio fails with 403 or 404 | Your `gh` token lacks the `user` scope. Edit the bio in **Settings → Public profile**, or run `gh auth refresh -s user`. |
| Skills are missing after cloning on Windows | Git created the `.claude/skills` symlinks as plain files. Use the plugin install, or clone with `git clone -c core.symlinks=true` and Developer Mode enabled. |
| The social preview did not change | GitHub has no API for it. Upload the PNG yourself in **Settings → General → Social preview**. |

## Contributing

Questions go to [Discussions (Q&A)](https://github.com/andrew-abdelmalak/github-presence-skills/discussions/categories/q-a). Bug reports, fixes, and better examples are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the skill conventions and the checks to run. Report security problems as described in [SECURITY.md](SECURITY.md).

## License

The code and skill instructions are released under the [MIT License](LICENSE).

The files in `skills/*/templates/`, and the text the skills generate for your repositories, are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). You can use them in your own projects without attribution. [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) is the Contributor Covenant 3.0, licensed CC BY-SA 4.0. [REUSE.toml](REUSE.toml) records all of this in machine-readable form.

This project is independent and is not affiliated with, sponsored by, or endorsed by GitHub, Inc. or Anthropic. "GitHub" is a trademark of GitHub, Inc.

## Acknowledgments

- The package structure follows the bundle pattern of Serge Bulaev's [linkedin-skills](https://github.com/sergebulaev/linkedin-skills): one theme, many focused skills, shared references, and "Not for X" disambiguation. No content was reused.
- The skill format follows the [Agent Skills specification](https://agentskills.io/specification) and Anthropic's [skill authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
- GitHub facts are sourced from [GitHub Docs](https://docs.github.com) and GitHub's REST API description.

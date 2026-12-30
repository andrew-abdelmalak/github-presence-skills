# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- The package checker now reports missing local Codex skill, logo and marketplace paths.

## [0.8.0] - 2026-12-28

### Added

- An OpenCode plugin that registers all nine skills, installed from GitHub with `opencode plugin add`.

## [0.7.0] - 2026-12-28

### Added

- Project-local installation and discovery in OpenCode for all nine skills.
- A README demo showing an excerpt of a real `github-repo-audit` run on this repository.
- `github-repo-audit`: launch checks for demos, one-command installs, default-branch CI results, secret history, support routes, issue triage, and Show HN readiness.
- `github-profile-optimizer`: optional GitKoi animation with a reviewed commit pin and read-only generation guidance.

### Changed

- `github-repo-hardening`: the Scorecard template pins `ossf/scorecard-action` v2.6.0 and `github/codeql-action/upload-sarif` v4.39.7.
- `github-readme-writer` and `github-community-files`: guidance for verified demos and install commands, and for setting realistic launch triage expectations.

## [0.6.0] - 2026-12-04

### Added

- Eval cases from real-use failures: `profile-no-private-repos`, `release-rewritten-history`, and `family-peer-portfolio`. `audit-go-public-trigger` now uses deterministic graders.
- `github-readme-writer`: a `review` mode that reports findings and writes nothing. `lint_readme.py` gains `--readme-dir`, so a draft is checked as if it sat in `.github/` or `docs/`.
- `github-repo-audit` and `github-repo-hardening`: the collectors report `branch_protected`, which covers classic branch protection that the rules endpoint does not show.

### Changed

- `github-repo-hardening`: rulesets are created `active`; `evaluate` mode is offered only on GitHub Enterprise Cloud, as its own approved command. Plan limits now cover the Scorecard action, which needs GitHub Advanced Security on private repositories, publishes no badge there, and sets `publish_results: false`. `github-community-files` also looks for existing default issue forms and `FUNDING.yml` in the `.github` repository's own `.github/` folder.
- `github-community-files`: supported versions in SECURITY.md stay a `TODO` until the user states them. The issue config template keeps blank issues on, and its Discussions link is conditional.
- `github-release-writer`: the publish command targets the reviewed commit's full SHA and reads notes from an absolute path outside the repository; backfilled releases use `--latest=false`.

### Fixed

- `github-repo-audit`: no false **Fix** for classic branch protection (E3), for repositories with more than 10 releases or with draft releases (D1, D4), or for a missing `.github/` folder, which now reads as absent instead of unknown. The pre-public secret search prints file names only and passes patterns with `-e`, so the private-key pattern runs. Pre-public secret hits are confirmed with the user before they block publishing, and secret findings report the file without a line number. A target named as `OWNER/REPO` is scanned in its own clone, not whatever tree is open. Local workflow checks include `.yaml` files. The collector reports `security_and_analysis` and `dependabot_alerts` (with gh's built-in `--jq`, no standalone jq needed), so E7 is scored from data, and private vulnerability reporting is scored once (C3). D2 flags a `CHANGELOG.md` that misses the latest release, C9 a stale `CITATION.cff` version, and D4 counts commits since the release instead of reading `pushedAt`. The secret search for assignments is case-insensitive and matches literal values (`.env`, YAML, JSON, quoted strings) while skipping code and variable references; it found no false hits on five real repositories. C1 needs a detected or recognizable license, not just a `LICENSE` file, and the trigger no longer claims code reviews. E4 also searches file contents. C5 treats a `config.yml`-only template folder as a Fix. The collector reads all labels, not the first 100, and no longer claims branch rules need admin. The example routes workflow and Dependabot fixes to `github-repo-hardening`. The examples confirm secret hits before blocking, count 16 of 32 checks, and show how to check Unknowns. C5 counts issue forms inherited from the owner's `.github` repository.
- `github-repo-hardening`: the posture script reports a missing Dependabot file as `false`, flags tag-pinned `docker://` actions, marks unreadable workflows unknown, and queries the Scorecard API only for confirmed public repositories. The example no longer claims file changes are active before their pull request merges, and private-repository plan limits name organization repositories only. A ruleset-only branch no longer reads as Unknown classic protection, the manual Scorecard lookup reports a 404 as not scanned, and the Scorecard template explains its upstream `read-all`. CodeQL advanced setup counts as enabled (Scorecard uploads are not mistaken for it), and an unscanned repository's `scorecard: null` is reported as not scanned. The ruleset drops required checks until CI has run, the example creates and commits its branch, and required checks must run on every pull request, not behind path filters. The Dependabot template notes which ecosystems lack SemVer cooldowns, and the evidence example uses collector fields. A top-level `permissions` block that grants any write scope (YAML comments and CRLF line endings handled) no longer counts as least privilege. The manual Scorecard lookup is limited to public repositories.
- `github-readme-writer`: `lint_readme.py` resolves links from the README's folder and `/` links from the repository root, decodes `%20`, ignores `?raw=true`, checks the target of linked badges, finds unfilled tokens inside code blocks, accepts underlined and HTML titles as the H1, and runs on Python 3.9. The example no longer shows an unsupported command. The linter also checks reference-style links and their definitions (footnotes excepted, and destinations on the next line accepted) and angle-bracket targets in links and definitions, ignores Go-template strings such as `{{.ID}}`, and checks local `<img src>` paths; the template links CONTRIBUTING and SECURITY at their real paths, and flags linked images without alt text; review mode lints from the README's own folder.
- `github-release-writer`: draft releases no longer set the previous release; backfilled notes stop at the target tag; the `git log` format flag is no longer swallowed by a comment; the example lands the changelog by pull request before releasing; the version advice no longer misstates what a breaking change gets at 1.0 or later. The release target must be the current tip of the default branch (or an existing tag on it), an existing draft's target is checked and reset to the reviewed commit when edited, a first release logs all history, merged pull requests are bounded by timestamps, filtered by ancestry so the previous release's pull request is not repeated while pull requests from rewritten history are kept, contributors include commit authors matched by login, version files are checked for drift and bumped before tagging, the release title can follow the repository's style, Security items stay visible under Fixed and behavior changes under a new Changed section, and read up to 1000, and stable notes start from the previous stable release. An existing draft for the proposed tag is edited instead of colliding with a new release.
- `github-community-files`: account-wide defaults put issue forms and `FUNDING.yml` in the `.github` repository's own `.github/` folder, as GitHub requires, and no longer link to one repository's advisory form. The code of conduct command creates `.github/` first. Label lookups page past 30 labels, and the CONTRIBUTING template no longer promises that failing checks block merges. A failed code of conduct fetch no longer leaves an empty file. LICENSE and code of conduct texts are fetched to scratch files and diffed before replacing an existing file. The CONTRIBUTING template shows the fork-and-push path for outside contributors, and the CONTRIBUTING and SUPPORT templates link sibling files by real path. CODEOWNERS entries are checked for write access. Account defaults require the `.github` repository to be public, both when detecting and when writing them. Default files in `OWNER/.github/docs/` are detected, README links follow files moved to `.github/`, the account-defaults example checks labels and private repositories, and label commands name the target repository, account-wide forms check their labels in every repository, and account-wide security policies give private repositories a contact address. The example CONTRIBUTING uses the fork path and claims no template or release tooling the project lacks.
- `github-profile-optimizer`: profile writes (`PATCH user`, `gh repo create`) are proposed only for the signed-in account; organization profiles are read from `ORG/.github`; a repository-level `user.email` that overrides the global fix is checked; the example sets the noreply email before committing and shows the push for approval. The GraphQL login is sent as a string, so all-digit logins work. External contributions are searched in public repositories only, so private repository names never reach a public profile; external pins need merged pull requests or direct commits, not just an issue, and the profile repository is never a pin candidate; pin checks confirm a README; email and social accounts are read from the API. The profile README check requires a public repository with `README.md` at its root, and external contributions exclude the user's own repositories.
- `github-upstream-contributor`: `gh repo fork` runs inside the clone so the `fork` remote exists; Git recovery uses `origin/HEAD`, resets authorship only for the user's own commits, and states the 30-day reflog window; the AI-policy search works with BSD `grep`; draft bodies live outside the clone. The AI-policy scan also reads `.github/AI_POLICY.md`, `docs/AI_POLICY.md`, `AGENTS.md`, and `CLAUDE.md`. Step 6 creates the branch that step 8 pushes. The example posts the issue comment and waits for the maintainer's reply before coding. The AI-policy scan also reads every pull request template location, and policy files are read in full, with fetch errors other than 404 reported as unknown. Vetting also finds pull requests linked by hand in the issue sidebar. Issue comments are read with `--json comments`, which works on gh versions where `--comments` fails; the issue search takes domain keywords and skips archived repositories; submodules are noted. When CONTRIBUTING requires a comment first, the skill waits for a maintainer before writing code. git-recovery sets the email before resetting authors, strips unwanted `Co-authored-by:` trailers, and covers DCO sign-offs.
- `github-repo-family`: existing markers are found anywhere in the README, new READMEs are staged explicitly, members without a README go to `github-readme-writer` first, and every repository's commands are shown for approval. Repository listing reads up to 1000 repositories, and README commits stage the README's real path. Peer families with no main repository are supported, READMEs are read in full, SECURITY.md and the 20-topic cap are checked, and re-runs use a fresh folder and branch. An approved badge-row change is the one edit allowed outside the markers.
- `github-discoverability`: Existing current topics are re-checked with exact-name topic lookups, a misclassified primary language gets `.gitattributes` Linguist overrides, and an existing preview image in the repository is offered for upload first. The social preview SVG and PNG are written outside the repository. Renames get their own approved command, and `gh repo rename` passes `--yes`, so it runs after the user's approval without a second prompt. Topic checks stay within the search rate limit.
- Shared rules and maintainer docs: pinned items are readable through `gh`; the release step targets a SHA; table commands note that `\|` is typed as `|`.

## [0.5.1] - 2026-12-03

### Fixed

- `github-upstream-contributor`: `gh repo fork` now runs without an `OWNER/REPO` argument, because `gh` ignores `--remote` when given one and the following `git push -u fork` failed. The Git recovery reference uses the remote names the skill creates, shows history rewrites first and runs them only on request, and is listed under Reference files.
- `github-repo-audit`: the pre-public history check lists commits and files instead of printing matched secret values with `git log -p`.
- `github-repo-hardening`: the posture script reads `.yaml` workflow and Dependabot files, accepts digest-pinned container actions, uses portable `grep` classes, reports a failed workflow listing as unknown instead of empty, and trims Scorecard output to the scores. Plan-limit links point at the right section, the ruleset falls back to `active` when `evaluate` is rejected, the example shows its `git push` and `gh pr create` commands for approval, and the private-repository secret scanning note is corrected.
- `github-readme-writer`: `lint_readme.py` accepts `--repo-root` before the README path, rejects it without a value, and allows `alt=""` for decorative images.
- `github-profile-optimizer`: pinned items are no longer described as invisible to the API, and the contribution diagnosis runs every step.
- Shared rules: `POST .../releases/generate-notes` is listed as read-only, because GitHub saves nothing.
- README, maintainer rules, and CONTRIBUTING name OpenAI Codex alongside Claude Code and Antigravity. The 0.4.0 entry now describes the Git recovery reference accurately.

### Changed

- The Scorecard template notes the extra permissions a private repository needs.

## [0.5.0] - 2026-11-30

### Added

- Native OpenAI Codex plugin support via `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`, plus OpenAI Codex install instructions in `README.md`.
- `scripts/check_skills.py`: validates `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json` against `.claude-plugin/plugin.json`.

## [0.4.0] - 2026-11-30

### Added

- `github-upstream-contributor`: Git recovery reference (`references/git-recovery.md`) covering accidental commits on `main`, wrong author emails, syncing a stale branch, reflog recovery of lost commits, and removing tracked secrets or large files before going public.

### Changed

- `github-profile-optimizer`: Replaced unmaintained `anuraghazra/github-readme-stats` in `references/contributions.md` with maintained self-hosted GitHub Actions (`stats-organization/github-readme-stats-action` and `github-stats-extended`).

## [0.3.0] - 2026-11-18

### Added

- Antigravity plugin manifest (`.antigravity-plugin/plugin.json`), install steps, and a version check that keeps it in step with the Claude Code manifest.

### Changed

- Skill text no longer names Claude Code tools; script steps also tell agents without `CLAUDE_SKILL_DIR` how to run them against the user's repository.

## [0.2.2] - 2026-10-19

### Changed

- GitHub facts re-verified against GitHub's documentation source on 2026-10-19, with additions: secret scanning settings that read `disabled` on public repositories, the features that need GitHub Secret Protection, the Advanced Security settings path, the 75-ruleset limit, Dependabot cooldown `include` and `exclude`, two more account-wide default files, and issue forms missing from two API fields.
- `github-upstream-contributor` triggers on requests such as "help me fix issue #12 in owner/repo".
- CONTRIBUTING and maintainer notes list every local check, and the `--sync-shared` step.

### Fixed

- Eval case `audit-connector-fallback` uses narrower graders and a regular expression the eval runner supports.

## [0.2.1] - 2026-10-19

### Added

- README section "What the skills run and send", listing every command and outside service the skills use.
- OpenSSF Scorecard badge in the README.

### Changed

- Every skill is self-contained: it carries a generated copy of the shared rules in `references/shared/`, so installs that copy single skills, such as `npx skills add`, keep the approval and writing rules. CI fails if a copy drifts or a link leaves its skill folder.
- CI installs its Python and npm tools from hash-locked files in `ci/`.

## [0.2.0] - 2026-10-18

### Added

- GitHub connector fallback: when `gh` is unavailable, the skills read files, issues, pull requests, releases, and repository metadata through GitHub MCP tools. Settings the connector cannot see are reported as Unknown.
- Audit reports end with a "How to check the Unknowns" list: one read-only command or settings path for each check the data source could not see.
- Eval case `audit-connector-fallback` (29 cases in total).

### Changed

- Skills create commits, pull requests, issues, and release notes under the user's identity only, with no AI co-author or "Generated with" line, unless the user asks for attribution or another project's policy requires AI disclosure.

## [0.1.0] - 2026-10-18

### Added

- Nine skills: `github-repo-audit`, `github-readme-writer`, `github-community-files`, `github-discoverability`, `github-release-writer`, `github-repo-hardening`, `github-profile-optimizer`, `github-repo-family`, and `github-upstream-contributor`.
- `github-repo-hardening`: rulesets, secret scanning and push protection, Dependabot with cooldown, private vulnerability reporting, CodeQL, Actions pinning and permissions, and OpenSSF Scorecard, with a read-only posture collector.
- Shared references: operating rules, verified GitHub facts, writing style, and badge guidance.
- `collect_repo_facts.sh`: read-only GitHub data collection for audits.
- `lint_readme.py`: a deterministic README checker used by `github-readme-writer`.
- README guidance: honest status labels, a Maintainers section, and architecture diagram rules. Profile README styles. Listing beyond GitHub. Socialify and release-drafter as options.
- `scripts/check_skills.py`: frontmatter, link, symlink, README, manifest, and eval-coverage checks, run in CI with the official `skills-ref` validator and `reuse lint`.
- Plugin evals: 28 cases, three or more per skill.
- OpenSSF Scorecard workflow for this repository.
- REUSE licensing: MIT for the package, CC0-1.0 for `skills/*/templates/`, CC-BY-SA-4.0 for `CODE_OF_CONDUCT.md`.

[Unreleased]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/andrew-abdelmalak/github-presence-skills/releases/tag/v0.1.0

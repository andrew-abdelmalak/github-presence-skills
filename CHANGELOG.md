# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- `github-repo-audit`: E3 no longer reports **Fix** for a branch with classic protection; the collector adds `branch_protected`, because the rules endpoint shows rulesets only.
- `github-repo-hardening`: rulesets are created `active`, and `evaluate` mode is offered only on GitHub Enterprise Cloud as its own approved command. The posture script reports a missing Dependabot file as `false` instead of unknown, flags tag-pinned `docker://` actions, and marks unreadable workflows unknown. The example reports file changes as pending until their pull request merges. Private-repository plan limits name organization repositories only.
- `github-readme-writer`: `lint_readme.py` resolves links from the README's own folder, treats a leading `/` as the repository root, decodes `%20`, ignores `?raw=true`, and runs on Python 3.9.
- `github-release-writer`: the publish command targets the reviewed commit's full SHA and uses a notes file written outside the repository; the 1.x example no longer suggests v1.0.0 for a breaking change.
- `github-profile-optimizer`: `PATCH user` is proposed only for the signed-in account; organizations use `PATCH orgs/ORG`.
- `github-community-files`: the code of conduct is written to `.github/`, and account-wide defaults no longer link to one repository's advisory form.
- `github-upstream-contributor`: the author-reset rebase applies only when every commit in the range is the user's.
- Shared rules: pinned items are readable through `gh`, so they are no longer listed as UI-only.
- `github-repo-audit`: D1 compares up to 100 tags and releases and confirms a suspect tag before calling it **Fix** (a repository with more than 10 releases got a false Fix). G1 searches with `git grep -l`, so secret values never print.
- `github-release-writer`: backfilled notes stop at the target tag; the example lands the changelog by pull request first, then shows the release command with the merge commit's SHA and an absolute notes path.
- `github-readme-writer`: the linter runs on a scratch draft with `--readme-dir`, and its repository root defaults to the enclosing git repository.
- `github-repo-hardening`: the posture script adds `branch_protected`, because `classic_protection` is `null` for unprotected branches too; the example JSON matches the script.
- `github-community-files`: the issue config template keeps blank issues on and marks the Discussions link as conditional; defaults name where files go in `OWNER/.github`; the code of conduct command creates `.github/` first.
- `github-discoverability`: `gh repo rename` passes `--yes`, so it runs non-interactively after the user's approval.
- `github-profile-optimizer`: a repository-level `user.email` overriding the global fix is checked; the example scorecard marks README checks N/A when no profile README exists.
- `github-upstream-contributor`: unreachable reflog entries expire after 30 days, not 90.
- Maintainer rules: the release command targets a SHA and uses a notes file.
- Round 3: `github-repo-audit` G1 passes patterns with `-e` (a pattern starting with dashes was read as an option, so the private-key search never ran); the collector reports a missing `.github/` or `ISSUE_TEMPLATE/` as `[]`, not unknown; D1 and D4 ignore draft releases. `github-community-files` puts default issue forms and `FUNDING.yml` in the `.github` repository's own `.github/` folder, as GitHub requires, and leaves supported versions as a `TODO` unless stated. `github-release-writer` keeps `--format` before the comment in its `git log` command. `lint_readme.py` checks the target of linked badges. `github-profile-optimizer` creates the profile repository only for the signed-in account, shows the push for approval, and reads organization profiles from `ORG/.github`. `github-readme-writer` gains a `review` mode that writes nothing, and its example no longer shows an unsupported command. `github-repo-family` finds existing markers anywhere in the README and shows every repository's commands. Scratch files (`ruleset.json`, pull request and comment bodies) live outside the repository.
- Round 4: supported versions in SECURITY.md stay a `TODO` until the user states them, in the file guide and template too. The Scorecard step and plan table say private repositories need GitHub Advanced Security, and the posture script no longer sends private repository names to the Scorecard API. Table commands note that `\|` is typed as `|`. `github-readme-writer` `review` mode has its own path through the workflow and writes nothing. `github-repo-family` stages `README.md` explicitly, so a new README is committed. `github-release-writer` excludes draft releases when it finds the previous release. Git recovery uses `origin/HEAD`, so it works for `master` and `trunk` too. `github-repo-family` sends a member with no README to `github-readme-writer` first.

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

[Unreleased]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.5.1...HEAD
[0.5.1]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/andrew-abdelmalak/github-presence-skills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/andrew-abdelmalak/github-presence-skills/releases/tag/v0.1.0

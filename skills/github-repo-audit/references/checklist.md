# Audit checklist

Every check the audit scores. **Severity** is the default; adjust it with the goal rules at the end. **Verify with** names the field from `collect_repo_facts.sh` (`repo.*`, `community.*`, ...) or the local check. **Fix with** names the skill that writes the fix.

## Contents

- [A. Front door](#a-front-door)
- [B. README](#b-readme)
- [C. Community health](#c-community-health)
- [D. Releases](#d-releases)
- [E. Trust signals](#e-trust-signals)
- [F. Layout](#f-layout)
- [G. Before going public](#g-before-going-public-pre-public-mode)
- [H. Launch readiness](#h-launch-readiness)
- [Adjusting severity to the goal](#adjusting-severity-to-the-goal)

Severity levels:
- **Critical**: a first-time visitor cannot tell what the project is or legally use it, or something is leaking.
- **Important**: visitors can use the project, but contributors or careful adopters will hesitate.
- **Nice**: polish.

Commands inside these tables escape the pipe character as `\|` for Markdown. Type each `\|` as a plain `|` when you run them.

## A. Front door

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| A1 | The description is set and says what the project is, in one specific sentence (not just the repository name restated) | Critical | `repo.description` | `github-discoverability` |
| A2 | 5 to 20 topics are set, covering language, domain, and project type | Important | `repo.repositoryTopics` | `github-discoverability` |
| A3 | The website field points to docs, a demo, or a package page when one exists | Nice | `repo.homepageUrl`; look for a docs site or published package | `github-discoverability` |
| A4 | A custom social preview image is set | Nice (Important before a public launch) | `repo.usesCustomOpenGraphImage` | `github-discoverability` |
| A5 | The name is readable and searchable: lowercase, hyphen-separated, and free of words like `test`, `final`, or `new` | Nice | `repo.name` | `github-discoverability` (warn about rename side effects) |

## B. README

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| B1 | A README exists in `.github/`, root, or `docs/` | Critical | Local Glob, or `community.files.readme` | `github-readme-writer` |
| B2 | The first paragraph says what the project does and who it is for | Critical | Read the first 20 lines | `github-readme-writer` |
| B3 | Install or setup steps exist, and their commands match the manifests and scripts | Critical | Compare the README commands with `package.json`, `pyproject.toml`, `Cargo.toml`, `Makefile`, and similar files | `github-readme-writer` |
| B4 | At least one runnable usage example | Important | Code block after the install steps | `github-readme-writer` |
| B5 | Relative links and images resolve | Important | Glob each relative path | `github-readme-writer` |
| B6 | Badges, if any, are backed by real services and number six or fewer per row | Nice | Compare with [badges.md](shared/badges.md) | `github-readme-writer` |
| B7 | The license statement matches the LICENSE file | Nice | README text against `repo.licenseInfo` | `github-readme-writer` |
| B8 | Size and scope: well under 500 KiB, and long reference material is moved to `docs/` or a docs site | Nice | File size, heading count | `github-readme-writer` |

## C. Community health

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| C1 | A LICENSE file that GitHub detects | Critical | `repo.licenseInfo` not null. For a local-only audit, a root `LICENSE*` that holds a recognizable license text; an empty or placeholder file is a **Fix** | `github-community-files` |
| C2 | `CONTRIBUTING.md` with real setup, test, and pull request steps | Important | `community.files.contributing`, local file | `github-community-files` |
| C3 | `SECURITY.md` and private vulnerability reporting enabled | Important | `repo.isSecurityPolicyEnabled`, `private_vulnerability_reporting.enabled` | `github-community-files` |
| C4 | `CODE_OF_CONDUCT.md` with a working reporting contact | Important | `community.files.code_of_conduct`, then look for an unfilled placeholder such as `[INSERT CONTACT METHOD]` or `[NOTE:` | `github-community-files` |
| C5 | Issue forms, with `config.yml` routing questions elsewhere | Important | `issue_template_dir` (YAML forms and Markdown templates; a folder with only `config.yml` has no form, and still blocks inherited ones, so it is a **Fix**), or local `.github/ISSUE_TEMPLATE/`. `repo.issueTemplates` and `community.files.issue_template` miss YAML issue forms, so use them only to confirm presence, never absence. With no local templates, forms in the owner's public `.github` repository apply (`gh api repos/OWNER/.github/contents/.github/ISSUE_TEMPLATE`): count those as Pass and name the source | `github-community-files` |
| C6 | Pull request template | Nice | `repo.pullRequestTemplates` | `github-community-files` |
| C7 | `SUPPORT.md`, or support channels listed in `config.yml` `contact_links` | Nice | Local files | `github-community-files` |
| C8 | `CODEOWNERS` when two or more maintainers own different areas | Nice | Local file | `github-community-files` |
| C9 | `CITATION.cff` for research software and datasets; when releases exist and it has a `version` key, that matches the latest one | Nice (N/A otherwise) | Local file | `github-community-files` |
| C10 | `good first issue` label exists, with open issues, when contributors are wanted | Nice | `labels`, `good_first_issues_open` | `github-community-files` (labels guidance) |

## D. Releases

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| D1 | Version tags have published GitHub Releases, not only tags | Important | `tags` against `releases` (100 of each), ignoring releases with `draft: true`. Count only version tags newer than the oldest release fetched; confirm a suspect tag with `gh release view TAG` before calling it **Fix** | `github-release-writer` |
| D2 | Release notes or `CHANGELOG.md` describe user-facing changes, not only commit lists. A `CHANGELOG.md` that exists must cover the latest published release | Important | Release bodies (`gh release view TAG --json body`; the collector gives only their length), local `CHANGELOG.md` | `github-release-writer` |
| D3 | Version numbers follow one scheme (SemVer or CalVer) consistently | Nice | Tag names | `github-release-writer` |
| D4 | The latest release is not far behind the default branch for a project that ships to users | Nice | Commits on the default branch since the newest release with `draft: false`: `gh api repos/OWNER/REPO/compare/TAG...BRANCH --jq .ahead_by`. `repo.pushedAt` also moves when other branches are pushed, so never use it alone | `github-release-writer` |

N/A for projects that do not ship versions, such as personal sites, notes, and course work.

## E. Trust signals

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| E1 | A CI workflow runs tests or builds on pull requests | Important | `workflows`, local `.github/workflows/*.y*ml` | Out of scope. Point to the project's CI tooling. |
| E2 | Dependency updates are automated (`.github/dependabot.yml` or a Renovate config) | Nice | `github_dir`, root files | `github-repo-hardening` |
| E3 | The default branch has a ruleset or classic protection | Nice (Important when accepting contributions) | Pass when `branch_rules` is non-empty or `branch_protected` is `true` (classic protection). Fix only when `branch_rules` is `[]` and `branch_protected` is `false`; `null` means Unknown. | `github-repo-hardening` |
| E4 | No tracked secrets: `.env`, private keys, `*.pem`, cloud credential files | Critical | `git ls-files` pattern match, plus the G1 content search (`git grep -lIE`, file names only) so a token inside source code is caught. Report paths only. | Out of scope. Rotate the secret, then remove it from history. |
| E5 | Maintenance status is stated when the project is unmaintained or archived | Important | `repo.isArchived`; last push more than a year ago without a status note | `github-readme-writer` |
| E6 | Workflows pin third-party actions to commit SHAs, set least-privilege `permissions`, and never check out pull request code under `pull_request_target` | Important (Critical if `pull_request_target` checks out PR code) | Local `.github/workflows/*.y*ml` | `github-repo-hardening` |
| E7 | Security features on: secret scanning with push protection, and Dependabot alerts (private vulnerability reporting is scored once, under C3) | Nice | `security_and_analysis` (secret scanning and push protection), `dependabot_alerts` | `github-repo-hardening` |

## F. Layout

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| F1 | The root holds entry-point files only (README, LICENSE, manifests, config). Stray scripts, notes, and data live in folders. | Nice | `root_files` | Describe the moves. Do not perform them. |
| F2 | Build output and dependencies are not tracked (`node_modules/`, `dist/`, `.venv/`, `target/`, `__pycache__/`) and are listed in `.gitignore` | Important | `git ls-files`, `.gitignore` | Describe the fix |
| F3 | No tracked file above 50 MiB. GitHub blocks files above 100 MiB. | Important | `git ls-files -z \| xargs -0 du -k` or similar, sorted | Suggest Git LFS or release assets |
| F4 | `.github/` holds workflows and templates, not unrelated files | Nice | `github_dir` | Describe the moves |
| F5 | Long documentation lives in `docs/` or a docs site, not in a 1,500-line README | Nice | README length, `docs/` | `github-readme-writer` |

## G. Before going public (pre-public mode)

Any confirmed finding here **blocks** publishing until resolved. Report the file and the kind of finding, never the secret value; give line numbers only for findings that are not secrets, such as G4. A G1 or G2 pattern hit can be harmless, such as `token = os.getenv("TOKEN")`: ask the user to confirm each hit without printing the matched line yourself.

| ID | Check | How |
|---|---|---|
| G1 | No secrets in tracked files | Search tracked files with `git grep -lIE -e '<pattern>'` (the `-e` keeps a pattern that starts with dashes from being read as an option), which prints file names only, never the match, for high-signal patterns: `-----BEGIN .*PRIVATE KEY-----`, `AKIA[0-9A-Z]{16}`, `ghp_[A-Za-z0-9]{36}`, `github_pat_`, `xox[baprs]-`, `sk-[A-Za-z0-9]{20,}`, `AIza[0-9A-Za-z_-]{35}`, and assignments of literal values to names containing `password`, `secret`, or `token`, as a separate case-insensitive search: `git grep -lIiE "(password\|secret\|token)[a-z0-9_]*(=[^[:space:]'\"\\\$()]{6,}$\|['\"]?[[:space:]]*:[[:space:]]+[^[:space:]'\"\\\$()]{6,}$\|['\"]?[[:space:]]*[:=][[:space:]]*['\"][^'\"]{6,}['\"][[:space:]]*,?$)"` (it matches `DB_PASSWORD=hunter2xyz`, `api_token = 'abc123456'`, and `password: hunter2xyz`, and skips code such as `token = re.compile(...)`, `os.getenv(...)`, and `$VARIABLE` references). If `gitleaks` is installed, offer `gitleaks detect --source . --redact`. |
| G2 | No secrets in history | Secrets deleted from the current tree remain in history. Offer `gitleaks detect --source . --log-opts="--all" --redact` if installed. Otherwise check all locally reachable refs with `git log --all --full-history -m -E -i -G "<pattern>" --format='%h' --name-only` for the patterns above. It lists commits and files without printing matched values; never use `git log -p` here. Pattern checks can miss unknown token formats, binary data, and secrets outside fetched refs. A confirmed hit means: rotate the secret first, then rewrite history or start a fresh repository. |
| G3 | Author emails the owner is comfortable publishing | `git log --all --format='%ae' \| sort -u`. Flag personal or work emails, and suggest the GitHub `noreply` address for future commits. |
| G4 | No internal references | Search for internal hostnames, `localhost` with ports in docs, absolute home paths (`/home/`, `/Users/`, `C:\Users\`), private IP ranges, and internal ticket IDs |
| G5 | License chosen and present | C1 must pass before publishing |
| G6 | Settings decided | Issues on or off, Discussions on or off, and wiki on or off, matching what the README promises |

## H. Launch readiness

Score these for a launch or announcement. Keep the existing description, topics, social preview, license, contribution guide, issue forms, and newcomer issue checks. Recommend a tagged release and changelog for versioned projects (D1 and D2).

| ID | Check | Severity | Verify with | Fix with |
|---|---|---|---|---|
| H1 | A short demo near the top of the README shows actual output | Nice | Open the GIF, screencast, or screenshot and compare it with a real run. **N/A** when there is nothing useful to show. | `github-readme-writer` |
| H2 | The README leads with one verified install command after prerequisites, where supported | Important | Compare B3's evidence with the shortest supported setup path. **N/A** when several steps are necessary. | `github-readme-writer` |
| H3 | The README links to a working live demo when there is one to share | Nice | Open the deployed URL and try the main path. **N/A** when a hosted demo does not fit; do not prescribe hosting for libraries or local tools. | `github-readme-writer` and `github-discoverability` |
| H4 | The default-branch tip has passing build and test checks | Important | Compare the tip SHA with the latest results for the build and test workflows (`gh run list -R OWNER/REPO --branch BRANCH --commit FULL_SHA --json workflowName,status,conclusion,url`), or check the equivalent external CI service. An older green run, a badge, or an unrelated successful workflow does not prove it. Report a pending run as pending (**Unknown**). | Out of scope. Point to the failing check or missing run. |
| H5 | The available history has been checked for secrets | Critical | Follow G2. A shallow clone, unavailable history, or a scan that did not complete is **Unknown**. State refs and scan limits; use one verdict for G2/H5 when both apply. | Out of scope. Rotate confirmed secrets first. |
| H6 | Questions have a staffed home | Nice | `repo.hasDiscussionsEnabled` plus README or issue-form routing to a working Discussions category or another support channel. **N/A** if the maintainers do not offer public support. | `github-community-files` |
| H7 | Someone owns issue triage after launch | Important if accepting issues | A maintainer confirms who monitors launch issues and when. Aim for first acknowledgment within one day if they can staff it; this is not a promise to resolve issues in a day. **N/A** when issues are closed by design. | Maintainer scheduling; `github-community-files` for any agreed public support expectations. |

**Announcement (unscored).** Show HN is optional. Check the current [Show HN rules](https://news.ycombinator.com/showhn.html) and [HN guidelines](https://news.ycombinator.com/newsguidelines.html). Recommend it only for a substantial project the submitter worked on personally, that readers can try, and that the submitter can discuss. Share the original project directly, make trying it easy, and start the title with `Show HN`. The submitter writes the post and comments themselves and submits manually. Give facts and questions to prepare, not generated submission copy; never solicit votes or comments. A minor update alone usually does not qualify.

## Adjusting severity to the goal

| Goal | Raise to Critical | Lower to Nice |
|---|---|---|
| Library or tool for other developers | B3, B4, D1 | A4 |
| Seeking contributors | C2, C5, C10 | D3 |
| Portfolio or job search | A4 | - |
| Research software or dataset | C9, D1 | C6 |
| Personal or experimental | none | C2 to C10 (mark N/A when the user says contributions are not wanted) |

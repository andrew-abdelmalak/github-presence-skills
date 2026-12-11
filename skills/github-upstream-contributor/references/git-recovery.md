# Git recovery and pre-PR history cleanup

## Contents

- [Committed on main instead of a feature branch](#committed-on-main-instead-of-a-feature-branch)
- [Wrong author email or unwanted attribution in local commits](#wrong-author-email-or-unwanted-attribution-in-local-commits)
- [Syncing a stale fork branch with upstream](#syncing-a-stale-fork-branch-with-upstream)
- [Recovering a lost commit or reset branch](#recovering-a-lost-commit-or-reset-branch)
- [Removing tracked secrets or large binaries before going public](#removing-tracked-secrets-or-large-binaries-before-going-public)

Run a history-rewriting command (`reset`, `rebase`, `amend`, `filter-repo`) only when the user asked for that fix, and show it first. These commands apply safely to **unpushed local branches** or a **private repository before its first public push**. Never rewrite commits already merged into an upstream project's default branch, and always show the exact command and wait for user approval before force-pushing (`git push --force-with-lease`).

## Committed on main instead of a feature branch

`origin/HEAD` stands for the remote's default branch (`main`, `master`, or `trunk`). If it is missing, run `git remote set-head origin --auto` once.

When local commits were made on `main` and have not been pushed:

```bash
git branch <feature-branch>          # keep the commits on the new branch
git reset --keep origin/HEAD         # move the local default branch back without clobbering uncommitted edits
git switch <feature-branch>
```

## Wrong author email or unwanted attribution in local commits

Verify what will be pushed:

```bash
git log origin/HEAD..HEAD --format='%h %an <%ae>%n%B'
```

- **Last commit only (unpushed):**
  ```bash
  git config user.email "ID+USERNAME@users.noreply.github.com"
  git commit --amend --reset-author --no-edit
  ```
- **Several unpushed commits on the current branch,** all authored by the user (check the log above first; `--reset-author` would claim anyone else's commits). Set `user.email` first, as above, or `--reset-author` reapplies the wrong address:
  ```bash
  git rebase origin/HEAD --exec 'git commit --amend --reset-author --no-edit'
  ```
- **Unwanted `Co-authored-by:` trailers** (for example from an AI tool): `--no-edit` keeps the message, so rewrite it. This drops every `Co-authored-by:` line, so re-add any human co-author by hand:
  ```bash
  git rebase origin/HEAD --exec 'git log -1 --format=%B | grep -vi "^Co-authored-by:" | git commit --amend --reset-author -F -'
  ```
- **DCO projects:** an old `Signed-off-by:` line no longer matches a reset author. Add `-s` to the amend so the new author signs off, and remove the stale line.

## Syncing a stale fork branch with upstream

Check whether the upstream project prefers merge commits or rebases in `CONTRIBUTING.md`. When rebasing is expected, use the remote that points at the upstream project: `origin` when the clone came from `gh repo clone OWNER/REPO` as in `SKILL.md` (the fork is the `fork` remote), or `upstream` when the clone came from the fork:

```bash
git fetch origin
git rebase origin/HEAD
```

If a rebase hits repeated conflicts and the user wants to abort cleanly:

```bash
git rebase --abort
```

## Recovering a lost commit or reset branch

Git keeps reflog entries for commits no longer on any branch for 30 days by default (`gc.reflogExpireUnreachable`), so recover soon:

```bash
git reflog -n 20
git branch recovered-work <commit-sha>
```

## Removing tracked secrets or large binaries before going public

Deleting a secret or a `>50 MiB` file in a new commit leaves it inside `.git/objects/` where anyone cloning the public repository can read it.

1. **If a secret ever touched a public remote:** rotate or revoke the credential first. History rewriting does not invalidate cached clones or forks.
2. **Purge the path from all commits in a fresh backup copy using `git-filter-repo`** (a separate tool: check `command -v git-filter-repo`, and do not install it without the user's approval):
   ```bash
   git filter-repo --invert-paths --path path/to/leaked-or-large-file
   ```
3. Add the path pattern to `.gitignore` before pushing.

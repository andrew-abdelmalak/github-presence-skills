# Git recovery and pre-PR history cleanup

## Contents

- [Committed on main instead of a feature branch](#committed-on-main-instead-of-a-feature-branch)
- [Wrong author email or unwanted attribution in local commits](#wrong-author-email-or-unwanted-attribution-in-local-commits)
- [Syncing a stale fork branch with upstream](#syncing-a-stale-fork-branch-with-upstream)
- [Recovering a lost commit or reset branch](#recovering-a-lost-commit-or-reset-branch)
- [Removing tracked secrets or large binaries before going public](#removing-tracked-secrets-or-large-binaries-before-going-public)

Every history-rewriting command (`reset`, `rebase`, `amend`, `filter-repo`) applies safely to **unpushed local branches** or a **private repository before its first public push**. Never rewrite commits already merged into an upstream project's default branch, and always show the exact command and wait for user approval before force-pushing (`git push --force-with-lease`).

## Committed on main instead of a feature branch

When local commits were made on `main` and have not been pushed:

```bash
git branch <feature-branch>          # keep the commits on the new branch
git reset --keep origin/main         # move local main back without clobbering uncommitted edits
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
- **Several unpushed commits on the current branch:**
  ```bash
  git rebase origin/main --exec 'git commit --amend --reset-author --no-edit'
  ```

## Syncing a stale fork branch with upstream

Check whether the upstream project prefers merge commits or rebases in `CONTRIBUTING.md`. When rebasing is expected:

```bash
git fetch upstream
git rebase upstream/main
```

If a rebase hits repeated conflicts and the user wants to abort cleanly:

```bash
git rebase --abort
```

## Recovering a lost commit or reset branch

Git retains unreachable commits locally until garbage collection runs (default 90 days):

```bash
git reflog -n 20
git branch recovered-work <commit-sha>
```

## Removing tracked secrets or large binaries before going public

Deleting a secret or a `>50 MiB` file in a new commit leaves it inside `.git/objects/` where anyone cloning the public repository can read it.

1. **If a secret ever touched a public remote:** rotate or revoke the credential first. History rewriting does not invalidate cached clones or forks.
2. **Purge the path from all commits in a fresh backup copy using `git-filter-repo`:**
   ```bash
   git filter-repo --invert-paths --path path/to/leaked-or-large-file
   ```
3. Add the path pattern to `.gitignore` before pushing.

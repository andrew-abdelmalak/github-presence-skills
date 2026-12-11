#!/usr/bin/env bash
# Collect read-only facts about one GitHub repository and print them as a
# single JSON object on stdout. Every call is a GET; nothing is changed.
#
# Usage:   collect_repo_facts.sh OWNER/REPO
# Exit:    0 success (individual fields may be null)
#          2 bad usage
#          3 gh CLI missing or not signed in
#          4 repository not found or not visible
#
# A null field means that call failed: not found, no permission, a
# network error, or rate limited. Treat null as Unknown.
set -uo pipefail

repo="${1:-}"
if [[ ! "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
  echo "usage: $(basename "$0") OWNER/REPO" >&2
  exit 2
fi
if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI not found; audit local files only" >&2
  exit 3
fi
if ! gh auth status >/dev/null 2>&1; then
  echo "gh is not signed in; the user can run 'gh auth login', or audit local files only" >&2
  exit 3
fi

gh repo view "$repo" --json name >/dev/null 2>&1 || { echo "repository not found or not visible to this gh account: $repo" >&2; exit 4; }

# Print the output of a gh command if it succeeded and is non-empty, else null.
fetch() {
  local out
  if out=$("$@" 2>/dev/null) && [[ -n "$out" ]]; then
    printf '%s' "$out"
  else
    printf 'null'
  fi
}

# Like fetch, but print [] when the path does not exist (HTTP 404), so absence is not Unknown.
fetch_dir() {
  local out err
  err=$(mktemp)
  if out=$("$@" 2>"$err") && [[ -n "$out" ]]; then printf '%s' "$out"
  elif grep -q "HTTP 404" "$err"; then printf '[]'
  else printf 'null'; fi
  rm -f "$err"
}

fields="name,nameWithOwner,description,homepageUrl,repositoryTopics,licenseInfo"
fields+=",latestRelease,usesCustomOpenGraphImage,isFork,isArchived,isTemplate"
fields+=",visibility,defaultBranchRef,hasIssuesEnabled,hasDiscussionsEnabled"
fields+=",hasWikiEnabled,isSecurityPolicyEnabled,codeOfConduct,fundingLinks"
fields+=",issueTemplates,pullRequestTemplates,stargazerCount,forkCount,pushedAt"
fields+=",primaryLanguage"

branch=$(gh repo view "$repo" --json defaultBranchRef --jq '.defaultBranchRef.name' 2>/dev/null)
gfi_query="repo:${repo} label:\"good first issue\" state:open is:issue"

printf '{'
printf '"repo":%s,' "$(fetch gh repo view "$repo" --json "$fields")"
printf '"community":%s,' "$(fetch gh api "repos/${repo}/community/profile" \
  --jq '{health_percentage, files: (.files | with_entries(.value |= (. != null)))}')"
printf '"private_vulnerability_reporting":%s,' "$(fetch gh api "repos/${repo}/private-vulnerability-reporting")"
# Security settings are visible to admins only; for others both fields are null (Unknown).
# gh's built-in --jq only: a standalone jq is not a requirement. Line 1 is the JSON, line 2 the admin flag.
repo_api=$(gh api "repos/${repo}" --jq '(.security_and_analysis | tojson), (.permissions.admin // false | tostring)' 2>/dev/null)
sa=$(printf '%s\n' "$repo_api" | sed -n 1p)
printf '"security_and_analysis":%s,' "${sa:-null}"
if [[ "$(printf '%s\n' "$repo_api" | sed -n 2p)" == "true" ]]; then
  # 204 means enabled, 404 means disabled (for an admin).
  va_err=$(mktemp)
  if gh api "repos/${repo}/vulnerability-alerts" --silent 2>"$va_err"; then va=true
  elif grep -q 'HTTP 404' "$va_err"; then va=false
  else va=null; fi
  rm -f "$va_err"
else
  va=null
fi
printf '"dependabot_alerts":%s,' "$va"
printf '"releases":%s,' "$(fetch gh api "repos/${repo}/releases?per_page=100" \
  --jq '[.[] | {tag_name, name, draft, prerelease, published_at, body_chars: (.body // "" | length)}]')"
printf '"tags":%s,' "$(fetch gh api "repos/${repo}/tags?per_page=100" --jq '[.[].name]')"
printf '"workflows":%s,' "$(fetch gh api "repos/${repo}/actions/workflows" \
  --jq '[.workflows[] | {name, path, state}]')"
printf '"root_files":%s,' "$(fetch gh api "repos/${repo}/contents/" --jq '[.[] | {name, type, size}]')"
printf '"github_dir":%s,' "$(fetch_dir gh api "repos/${repo}/contents/.github" --jq '[.[] | {name, type}]')"
printf '"issue_template_dir":%s,' "$(fetch_dir gh api "repos/${repo}/contents/.github/ISSUE_TEMPLATE" --jq '[.[] | .name]')"
printf '"labels":%s,' "$(fetch gh label list -R "$repo" --limit 1000 --json name --jq '[.[].name]')"
printf '"good_first_issues_open":%s,' "$(fetch gh api -X GET search/issues -f q="$gfi_query" --jq '.total_count')"
if [[ -n "$branch" ]]; then
  printf '"branch_rules":%s,' "$(fetch gh api "repos/${repo}/rules/branches/${branch}" --jq '[.[].type]')"
  # Classic branch protection does not show in the rules endpoint; .protected is readable by anyone.
  printf '"branch_protected":%s' "$(fetch gh api "repos/${repo}/branches/${branch}" --jq .protected)"
else
  printf '"branch_rules":null,"branch_protected":null'
fi
printf '}\n'

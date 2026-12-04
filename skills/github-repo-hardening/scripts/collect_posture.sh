#!/usr/bin/env bash
# Collect a repository's security posture as one JSON object. Read-only: every
# call is a GET. Many settings need admin rights; a null field means the call
# failed or was not permitted, and must be reported as Unknown.
#
# Usage:   collect_posture.sh OWNER/REPO
# Exit:    0 success, 2 bad usage, 3 gh CLI missing or not signed in,
#          4 repository not found or not visible
set -uo pipefail

repo="${1:-}"
if [[ ! "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
  echo "usage: $(basename "$0") OWNER/REPO" >&2
  exit 2
fi
command -v gh >/dev/null 2>&1 || { echo "gh CLI not found" >&2; exit 3; }
gh auth status >/dev/null 2>&1 || { echo "gh is not signed in" >&2; exit 3; }
gh repo view "$repo" --json name >/dev/null 2>&1 || { echo "repository not found or not visible to this gh account: $repo" >&2; exit 4; }

fetch() {
  local out
  if out=$("$@" 2>/dev/null) && [[ -n "$out" ]]; then printf '%s' "$out"; else printf 'null'; fi
}

# 204 means enabled, 404 disabled. Non-admins also get 404, so without admin
# rights the answer is unknown.
status_204() {
  local code
  [[ "$admin" == "true" ]] || { printf 'null'; return; }
  code=$(gh api "repos/${repo}/$1" --silent -i 2>/dev/null | head -1 | awk '{print $2}')
  case "$code" in
    204) printf 'true' ;;
    404) printf 'false' ;;
    *) printf 'null' ;;
  esac
}

info=$(fetch gh api "repos/${repo}" --jq '{private, archived, fork, default_branch, permissions: .permissions.admin, security_and_analysis}')
branch=$(gh api "repos/${repo}" --jq .default_branch 2>/dev/null)
admin=$(gh api "repos/${repo}" --jq .permissions.admin 2>/dev/null)

# Workflow files: flag unpinned actions, missing top-level permissions, pull_request_target.
# null when the listing fails for any reason other than "no workflows folder" (404).
workflows='[]'
err=$(mktemp)
names=$(gh api "repos/${repo}/contents/.github/workflows" --jq '.[] | select(.type=="file") | select(.name | test("\\.ya?ml$")) | .name' 2>"$err") || {
  grep -q "HTTP 404" "$err" || workflows='null'
  names=''
}
rm -f "$err"
if [[ -n "$names" ]]; then
  items=()
  while IFS= read -r name; do
    body=$(gh api -H "Accept: application/vnd.github.raw+json" "repos/${repo}/contents/.github/workflows/${name}" 2>/dev/null) || {
      items+=("{\"file\":\"${name}\",\"unpinned_uses\":null,\"top_level_permissions\":null,\"pull_request_target\":null}")
      continue
    }
    # Any non-local uses: (actions, reusable workflows, docker://) not pinned to a commit SHA or image digest.
    unpinned=$(printf '%s\n' "$body" | grep -E "^[[:space:]]*-?[[:space:]]*uses:[[:space:]]+['\"]?[^./'\"[:space:]]" | grep -vcE '@([0-9a-f]{40}|sha256:[0-9a-f]{64})')
    # true only when a top-level permissions key exists and grants no write scope (write-all, contents: write, ...).
    perms=$(printf '%s\n' "$body" | awk '{sub(/\r$/, "")} /^permissions:/{f=1; v=$0; sub(/^permissions:[ \t]*/, "", v); sub(/[ \t]*#.*/, "", v); if (v != "") {print v; exit}; print "{}"; next} f && /^[^ \t#]/{exit} f{l=$0; sub(/[ \t]*#.*/, "", l); print l}')
    if [ -n "$perms" ] && ! printf '%s\n' "$perms" | grep -qi 'write'; then top_perms=true; else top_perms=false; fi
    prt=$(printf '%s\n' "$body" | grep -q 'pull_request_target' && echo true || echo false)
    items+=("{\"file\":\"${name}\",\"unpinned_uses\":${unpinned:-0},\"top_level_permissions\":${top_perms},\"pull_request_target\":${prt}}")
  done <<< "$names"
  workflows="[$(IFS=,; echo "${items[*]}")]"
fi

printf '{'
printf '"repo":%s,' "$info"
printf '"rulesets":%s,' "$(fetch gh api "repos/${repo}/rulesets" --jq '[.[] | {name, target, enforcement}]')"
if [[ -n "$branch" ]]; then
  printf '"rules_on_default_branch":%s,' "$(fetch gh api "repos/${repo}/rules/branches/${branch}" --jq '[.[].type] | unique')"
  # .protected is true for classic protection or rulesets, false when neither applies; readable by anyone.
  printf '"branch_protected":%s,' "$(fetch gh api "repos/${repo}/branches/${branch}" --jq .protected)"
  printf '"classic_protection":%s,' "$(fetch gh api "repos/${repo}/branches/${branch}/protection" --jq '{enforce_admins: .enforce_admins.enabled, reviews: (.required_pull_request_reviews != null), checks: (.required_status_checks != null)}')"
else
  printf '"rules_on_default_branch":null,"branch_protected":null,"classic_protection":null,'
fi
printf '"dependabot_alerts":%s,' "$(status_204 vulnerability-alerts)"
printf '"dependabot_security_updates":%s,' "$(fetch gh api "repos/${repo}/automated-security-fixes" --jq .enabled)"
# true if either file exists, false if both return 404, null if a call failed otherwise.
file_exists() {
  local err out
  err=$(mktemp)
  if gh api "repos/${repo}/contents/$1" --silent 2>"$err"; then out=true
  elif grep -q "HTTP 404" "$err"; then out=false
  else out=null; fi
  rm -f "$err"
  printf '%s' "$out"
}
dependabot_config=$(file_exists .github/dependabot.yml)
[[ "$dependabot_config" == "true" ]] || {
  yaml=$(file_exists .github/dependabot.yaml)
  [[ "$yaml" == "false" && "$dependabot_config" == "null" ]] || dependabot_config=$yaml
}
printf '"dependabot_config":%s,' "$dependabot_config"
printf '"private_vulnerability_reporting":%s,' "$(fetch gh api "repos/${repo}/private-vulnerability-reporting" --jq .enabled)"
printf '"codeql_default_setup":%s,' "$(fetch gh api "repos/${repo}/code-scanning/default-setup" --jq '.state | @json')"
printf '"workflows":%s,' "$workflows"
# Scorecard has no public results for private repositories; skip the call so the name is not sent.
# Fail closed: query only when the repository is confirmed public.
if [[ "$(gh api "repos/${repo}" --jq .private 2>/dev/null)" == "false" ]]; then
  scorecard=$(fetch curl -sf --max-time 20 "https://api.scorecard.dev/projects/github.com/${repo}")
else
  scorecard=null
fi
# The full Scorecard response is about 8 KB of check details; keep only the scores when jq is present.
if [[ "$scorecard" != "null" ]] && command -v jq >/dev/null 2>&1; then
  scorecard=$(printf '%s' "$scorecard" | jq -c '{date, score, checks: [.checks[] | {name, score}]}' 2>/dev/null || printf '%s' "$scorecard")
fi
printf '"scorecard":%s' "$scorecard"
printf '}\n'

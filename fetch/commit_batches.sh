#!/usr/bin/env bash
# commit_batches.sh "message" PATH...
# Add + commit + push new/changed/deleted files under PATH in batches of <= 900 MB,
# because GitHub refuses a single push over 2 GB. Retries rebase + push 3 times per batch.
set -euo pipefail
msg=$1; shift
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
LIMIT=900000000; tot=0; n=0; list=$(mktemp)
# 5 GB repo cap (owner rule 2026-12-12): repo size on GitHub + every new/changed file of this run must stay < 5 GB.
# Same file name + size in several sets = one git blob: count it once (else a set copy looks 3x bigger than it is).
add=$(git ls-files -z -o -m --exclude-standard -- "$@" | while IFS= read -r -d '' f; do
        if [ -f "$f" ]; then printf '%s %s\n' "$(basename "$f")" "$(stat -c %s "$f")"; fi; done | sort -u | awk '{s+=$2} END{print s+0}')
if [ -f fetch/size_cap.py ]; then
  python3 fetch/size_cap.py "$add" || { echo "5 GB repo cap: nothing pushed (see the error above)"; exit 1; }
fi
flush() {
  [ -s "$list" ] && git add -A --pathspec-from-file="$list" --pathspec-file-nul
  : > "$list"; tot=0
  git diff --cached --quiet && return 0
  n=$((n+1)); git commit -q -m "$msg (part $n)"
  # Generated files (SMOKE.md, MANIFEST.txt): if another run pushed meanwhile, keep THIS run's copy.
  for i in 1 2 3; do
    git pull -q --rebase --autostash -X theirs && git push -q && return 0
    git rebase --abort 2>/dev/null || true; sleep 10
  done
  return 1
}
while IFS= read -r -d '' f; do
  printf '%s\0' "$f" >> "$list"
  if [ -f "$f" ]; then tot=$((tot + $(stat -c %s "$f"))); fi
  if [ "$tot" -ge "$LIMIT" ]; then flush; fi
done < <(git ls-files -z -o -m -d --exclude-standard -- "$@" | sort -zu)
flush
echo "pushed $n commit(s)"

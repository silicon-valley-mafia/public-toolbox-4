#!/bin/sh
# smoke_checks.sh: unpack every debs/<set> into ONE prefix (no root needed), then run each
# line "name | command" of fetch/checks.txt and write debs/SMOKE.md. Never fails the job:
# the table is the result. $P = the prefix, $R = the repo root, both available to the commands.
# Optional env: SETS (glob of debs/ sets, default *), CHECKS (glob of check files, default fetch/checks.txt),
# SMOKE (report name in debs/, default SMOKE.md).
R=$(pwd); P=/tmp/tbx; rm -rf "$P"; export R P
OUT="$R/debs/${SMOKE:-SMOKE.md}"
for s in "$R"/debs/${SETS:-*}/; do
  python3 "$R/tools/unpack_debs.py" "${s%/}" "$P" > /tmp/unpack.log 2>&1 \
    && tail -2 /tmp/unpack.log || echo "UNPACK FAILED $(basename "$s"): $(tail -c 400 /tmp/unpack.log)"
done
PATH="$P/bin:$PATH"; export PATH
W=/tmp/smoke; rm -rf "$W"; mkdir -p "$W"; cd "$W" || exit 0
{
  echo "# Smoke test ($(date -u +%F), $(. /etc/os-release; echo "$PRETTY_NAME"), glibc $(ldd --version 2>&1 | head -1 | grep -oE '[0-9]+\.[0-9]+$'))"
  echo
  echo "Every set unpacked with \`tools/unpack_debs.py\` as a normal user into one prefix, then each check run once."
  echo
  echo "| check | result | first output line |"
  echo "|---|---|---|"
} > "$OUT"
(cd "$R" && cat ${CHECKS:-fetch/checks.txt}) | grep -v '^[[:space:]]*#' | grep '|' | while IFS='|' read -r name cmd; do
  name=$(echo "$name" | xargs)
  out=$(timeout 300 sh -c "$cmd" 2>&1 < /dev/null); rc=$?
  if [ $rc -eq 0 ]; then res=PASS; pick="head -1"; else res="FAIL ($rc)"; pick="tail -1"; fi
  line=$(printf '%s' "$out" | grep -v '^[[:space:]]*$' | $pick | cut -c1-180 | tr '|' '/')
  echo "| $name | $res | $line |" | tee -a "$OUT"
  [ $rc -eq 0 ] || { echo "::group::$name output (first 20 + last 20 lines)"; printf '%s\n' "$out" | head -20; echo ...; printf '%s\n' "$out" | tail -20; echo "::endgroup::"; }
done
exit 0

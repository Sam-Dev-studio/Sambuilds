#!/bin/sh
# Behaviour tests for samsh. Run with: make test
set -u
sh_bin="$(cd "$(dirname "$0")" && pwd)/samsh"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp" || exit 1
pass=0; fail=0
check() { # name expected actual
  if [ "$2" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1: expected [$2] got [$3]"; fi
}
run() { "$sh_bin" -c "$1" 2>/dev/null; }

check "simple command" "hello" "$(run 'echo hello')"
check "quotes keep spaces" "a  b | c" "$(run "echo 'a  b | c'")"
check "pipeline" "3" "$(run "printf 'a\nb\nc\n' | wc -l" | tr -d ' ')"
check "three stages" "B" "$(run "printf 'b\na\n' | sort | tail -n 1 | tr a-z A-Z")"
run 'echo one>out.txt'; run 'echo two >> out.txt'
check "redirect and append" "one two" "$(tr '\n' ' ' < out.txt | sed 's/ $//')"
check "input redirect" "one" "$(run 'head -n 1 < out.txt')"
run 'false'; check "exit status" "1" "$?"
run 'no-such-command-xyz'; check "missing command" "127" "$?"
run 'echo |'; check "syntax error" "2" "$?"
run "echo 'open"; check "unterminated quote" "2" "$?"
check "cd and status" "/
0" "$(printf 'cd /\npwd\nstatus\n' | "$sh_bin")"
check "comments" "ok" "$(run 'echo ok # ignored')"

echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]

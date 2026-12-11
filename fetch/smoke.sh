#!/bin/sh
# smoke.sh SETDIR  -> unpack SETDIR into a fresh prefix and use the tool once.
# Prints one line: RESULT <set> <PASS|FAIL> <detail>
set -u
S="$1"; N=$(basename "$S"); P="/tmp/p-$N"; rm -rf "$P"
fail() { echo "RESULT $N FAIL $*"; exit 0; }
python3 tools/unpack_debs.py "$S" "$P" >/tmp/unpack-$N.log 2>&1 || fail "unpack: $(tail -c 200 /tmp/unpack-$N.log)"
PATH="$P/bin:$PATH"; export PATH
cd /tmp
case "$N" in
  icarus*)
    cat > tb.v <<'V'
module mux2(input a, b, s, output y); assign y = s ? b : a; endmodule
module tb; reg a, b, s; wire y; integer e = 0;
  mux2 u(a, b, s, y);
  initial begin
    $dumpfile("tb.vcd"); $dumpvars(0, tb);
    a = 0; b = 1; s = 0; #1 if (y !== 0) e = e + 1;
    s = 1; #1 if (y !== 1) e = e + 1;
    if (e == 0) $display("PASS"); else $display("FAIL");
  end
endmodule
V
    V=$(iverilog -V 2>&1 | head -1) || fail "iverilog -V"
    iverilog -o tb.vvp tb.v 2>err.txt || fail "compile: $(head -c 200 err.txt)"
    vvp tb.vvp > out.txt 2>&1 || fail "vvp: $(head -c 200 out.txt)"
    grep -q PASS out.txt && [ -s tb.vcd ] || fail "sim: $(head -c 200 out.txt)"
    echo "RESULT $N PASS $V" ;;
  graphviz*)
    echo 'digraph fsm { IDLE -> RUN [label=start]; RUN -> IDLE [label=done]; }' > g.dot
    dot -Tsvg g.dot > g.svg 2>err.txt && grep -q '<svg' g.svg || fail "svg: $(head -c 200 err.txt)"
    if ! { dot -Tpng g.dot > g.png 2>err.txt && [ "$(head -c 4 g.png | tail -c 3)" = PNG ]; }; then
      W="$P/usr/lib/x86_64-linux-gnu/graphviz"
      D=$(dot -c -v 2>&1 | grep -iE 'error|cannot|fail|not' | head -3 | tr '\n' ' ')
      fail "png: plugins=$(ls "$W" 2>/dev/null | grep -c so) config=$(wc -c < "$W/config6a" 2>/dev/null) diag: $D"
    fi
    echo "RESULT $N PASS $(dot -V 2>&1 | head -1)" ;;
  *) echo "RESULT $N SKIP no smoke test" ;;
esac

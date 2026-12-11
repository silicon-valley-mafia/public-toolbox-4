# Which set runs where (tested 2026-12-11)

Unpacked with tools/unpack_debs.py as a normal user (no root), then used once
(Icarus: compile + simulate a mux testbench with a VCD; Graphviz: dot to SVG and PNG).
Pick a set marked PASS for a system with the same or newer glibc (`ldd --version`).

| test image | glibc | set | result | detail |
|---|---|---|---|---|
| debian:bookworm-slim | glibc-2.36 | graphviz-bookworm | PASS | dot - graphviz version 2.43.0 (0) |
| debian:bookworm-slim | glibc-2.36 | icarus-bookworm | PASS | Icarus Verilog version 11.0 (stable) () |
| debian:bookworm-slim | glibc-2.36 | icarus-trixie | FAIL | compile: /tmp/p-icarus-trixie/usr/lib/x86_64-linux-gnu/ivl/ivl: /lib/x86_64-linux-gnu/libstdc++.so.6: version `GLIBCXX_3.4.32' not found (required by /tmp/p-icarus-trixie/usr/lib/x86_64-linux-gnu/ivl/ivl) |
| debian:trixie-slim | glibc-2.41 | graphviz-bookworm | PASS | dot - graphviz version 2.43.0 (0) |
| debian:trixie-slim | glibc-2.41 | icarus-bookworm | PASS | Icarus Verilog version 11.0 (stable) () |
| debian:trixie-slim | glibc-2.41 | icarus-trixie | PASS | Icarus Verilog version 12.0 (stable) () |
| python:3.12-slim | glibc-2.41 | graphviz-bookworm | PASS | dot - graphviz version 2.43.0 (0) |
| python:3.12-slim | glibc-2.41 | icarus-bookworm | PASS | Icarus Verilog version 11.0 (stable) () |
| python:3.12-slim | glibc-2.41 | icarus-trixie | PASS | Icarus Verilog version 12.0 (stable) () |
| ubuntu:22.04 | glibc-2.35 | graphviz-bookworm | PASS | dot - graphviz version 2.43.0 (0) |
| ubuntu:22.04 | glibc-2.35 | icarus-bookworm | PASS | Icarus Verilog version 11.0 (stable) () |
| ubuntu:22.04 | glibc-2.35 | icarus-trixie | FAIL | compile: /tmp/p-icarus-trixie/usr/lib/x86_64-linux-gnu/ivl/ivl: /lib/x86_64-linux-gnu/libstdc++.so.6: version `GLIBCXX_3.4.32' not found (required by /tmp/p-icarus-trixie/usr/lib/x86_64-linux-gnu/ivl/ivl) |
| ubuntu:24.04 | glibc-2.39 | graphviz-bookworm | PASS | dot - graphviz version 2.43.0 (0) |
| ubuntu:24.04 | glibc-2.39 | icarus-bookworm | PASS | Icarus Verilog version 11.0 (stable) () |
| ubuntu:24.04 | glibc-2.39 | icarus-trixie | PASS | Icarus Verilog version 12.0 (stable) () |

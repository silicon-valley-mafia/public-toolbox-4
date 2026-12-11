# Which set runs where (tested 2026-12-11)

Unpacked with tools/unpack_debs.py as a normal user (no root), then used once
(Icarus: compile + simulate a mux testbench with a VCD; Graphviz: dot to SVG and PNG).
Pick a set marked PASS for a system with the same or newer glibc (`ldd --version`).

| test image | glibc | set | result | detail |
|---|---|---|---|---|
| debian:bookworm-slim | glibc-2.36 | graphviz-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| debian:bookworm-slim | glibc-2.36 | icarus-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| debian:bookworm-slim | glibc-2.36 | icarus-trixie | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| debian:trixie-slim | glibc-2.41 | graphviz-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| debian:trixie-slim | glibc-2.41 | icarus-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| debian:trixie-slim | glibc-2.41 | icarus-trixie | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| python:3.12-slim | glibc-2.41 | graphviz-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| python:3.12-slim | glibc-2.41 | icarus-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| python:3.12-slim | glibc-2.41 | icarus-trixie | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| ubuntu:22.04 | glibc-2.35 | graphviz-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| ubuntu:22.04 | glibc-2.35 | icarus-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| ubuntu:22.04 | glibc-2.35 | icarus-trixie | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| ubuntu:24.04 | glibc-2.39 | graphviz-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| ubuntu:24.04 | glibc-2.39 | icarus-bookworm | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |
| ubuntu:24.04 | glibc-2.39 | icarus-trixie | FAIL | unpack: File "/__w/public-toolbox-4/public-toolbox-4/tools/unpack_debs.py", line 202 |

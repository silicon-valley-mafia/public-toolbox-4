# public-toolbox-4 - Linux x86_64 binaries (no root needed)

Open-source command-line tools as **Debian packages + their libraries**, unpacked and run
by a normal user: no apt, no dpkg, no root, no compiler. Index of all toolboxes:
[public-toolbox-index](https://github.com/silicon-valley-mafia/public-toolbox-index).

| set (`debs/<set>/`) | gives you | needs glibc |
|---|---|---|
| `icarus-trixie` | Icarus Verilog **12.0** (`iverilog`, `vvp`) | >= 2.38 |
| `icarus-bookworm` | Icarus Verilog **11.0** | >= 2.35 (tested on Ubuntu 22.04: the unpacker falls back to the system's libstdc++ when the bundled one is too new) |
| `graphviz-bookworm` | Graphviz `dot`, `neato`, ... (SVG, PNG, PDF) | >= 2.35 |

Tested results per Linux version: **[debs/COMPAT.md](debs/COMPAT.md)** (check yours with `ldd --version`).

## Use

```sh
python3 tools/unpack_debs.py debs/icarus-trixie ~/opt     # pure Python, a few seconds
python3 tools/unpack_debs.py debs/graphviz-bookworm ~/opt # same prefix is fine
export PATH=~/opt/bin:$PATH
iverilog -o tb.vvp tb.v && vvp tb.vvp
dot -Tpng fsm.dot -o fsm.png
```

`~/opt/bin` holds small wrappers: each sets the library path for that one program only
(your other programs are untouched) and passes Icarus its module folder (`-B`/`-M`).

**1 MB fetch limit?** Every file over 950,000 bytes is also in `store/parts/` as a
STORE-zip in parts; join in order, `python3 -m zipfile -e joined.zip out/`, check the
SHA-256 in `store/MANIFEST.csv`. Each `debs/<set>/MANIFEST.txt` lists SHA-256 of every `.deb`.

## Adding a tool

Add `fetch/requests/<name>@<bookworm|trixie>.txt` (package names; `+pkg` = always ship).
The `fetch-debs` workflow downloads the full dependency set inside `debian:<suite>`,
tests the unpack on 5 Linux images, rewrites `debs/COMPAT.md`, splits big files and commits.

Licences: upstream Debian package licences apply (Icarus Verilog GPL-2, Graphviz EPL-1.0,
libraries under their own licences; copyright files are inside each `.deb`).

#!/bin/sh
# tex_env.sh PREFIX - make an unpacked TeX Live (tools/unpack_debs.py) usable without root.
# Debian builds texmf.cnf, the file database and the format files in its install scripts, which an
# unpack skips; this does those steps into PREFIX/var/lib/texmf and writes /tmp/tbx-tex.env.
# Then:  . /tmp/tbx-tex.env && pdflatex file.tex
set -e
P=$(cd "$1" && pwd)
V="$P/var/lib/texmf"; mkdir -p "$V/web2c"
CNF=$(find "$P/usr/share/texlive/texmf-dist/web2c" "$P/usr/share/texmf/web2c" "$P/etc/texmf/web2c" -name texmf.cnf 2>/dev/null | head -1)
[ -n "$CNF" ] || { echo "no texmf.cnf found under $P"; exit 1; }
cat > /tmp/tbx-tex.env <<EOF
export PATH="$P/bin:\$PATH"
export TEXMFCNF="$(dirname "$CNF")"
export TEXMFROOT="$P/usr/share/texlive"
export PERL5LIB="$P/usr/share/texlive/tlpkg:$P/usr/share/texlive/texmf-dist/scripts/texlive\${PERL5LIB:+:\$PERL5LIB}"
export TEXMFDIST="$P/usr/share/texlive/texmf-dist"
export TEXMFMAIN="$P/usr/share/texmf"
export TEXMFLOCAL="$P/usr/local/share/texmf"
export TEXMFSYSVAR="$V" TEXMFVAR="$V"
export TEXMFSYSCONFIG="$P/etc/texmf" TEXMFCONFIG="$P/etc/texmf"
export TEXMFHOME="\$HOME/texmf"
export TEXMF="{$P/usr/share/texmf,$P/usr/share/texlive/texmf-dist}"
export TEXINPUTS=".:$P/usr/share/texmf//:$P/usr/share/texlive/texmf-dist//:"
export TEXFONTMAPS=".:$V/fonts/map//:$P/usr/share/texmf//:$P/usr/share/texlive/texmf-dist//"
export TEXFORMATS=".:$V/web2c//"
EOF
. /tmp/tbx-tex.env
mktexlsr "$P/usr/share/texmf" "$P/usr/share/texlive/texmf-dist" "$V" || true
# Debian generates fmtutil.cnf / updmap.cfg from fragments in its install scripts (update-fmtutil,
# update-updmap); an unpack skips that, so merge the fragments here into the paths the tools expect.
W="$P/usr/share/texlive/texmf-dist/web2c"; mkdir -p "$W" "$V"
# web2c/fmtutil.cnf and updmap.cfg are symlinks to generated var/lib/texmf/*-TEXLIVEDIST files; writing
# through them fills the generated file.
FMT="$W/fmtutil.cnf"
if [ ! -s "$FMT" ]; then
  F=$(find "$P/var/lib/tex-common/fmtutil-cnf" "$P/etc/texmf/fmt.d" -name '*.cnf' 2>/dev/null | sort)
  echo "fmtutil fragments: $(echo $F | wc -w)"
  [ -n "$F" ] && cat $F > "$FMT"
fi
U=$(find "$P/var/lib/tex-common/fontmap-cfg" "$P/etc/texmf/updmap.d" -name '*.cfg' 2>/dev/null | sort)
echo "fontmap fragments: $(echo $U | wc -w)"
if [ -n "$U" ]; then
  [ -s "$W/updmap.cfg" ] || cat $U > "$W/updmap.cfg"
  updmap-sys --cnffile "$W/updmap.cfg" >/dev/null 2>&1 || true
fi
mktexlsr "$V" >/dev/null 2>&1 || true
fmtutil-sys --cnffile "$FMT" --fmtdir "$V/web2c" --byfmt pdflatex || fmtutil --cnffile "$FMT" --fmtdir "$V/web2c" --byfmt pdflatex
fmtutil-sys --cnffile "$FMT" --fmtdir "$V/web2c" --byfmt xelatex >/dev/null 2>&1 || true
echo "ready: . /tmp/tbx-tex.env"

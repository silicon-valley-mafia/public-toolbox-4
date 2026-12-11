# Smoke test (2026-12-11, Debian GNU/Linux 13 (trixie), glibc 2.41)

Every set unpacked with `tools/unpack_debs.py` as a normal user into one prefix, then each check run once.

| check | result | first output line |
|---|---|---|
| libreoffice version | PASS | LibreOffice 26.8.3.1 680(Build:1) |
| libreoffice txt to pdf | PASS | I/O warning : failed to load external entity "/usr/share/liblangtag/language-subtag-registry.xml" |
| pandoc | PASS | pandoc 3.1.11.1 |
| tesseract | PASS | tesseract 5.5.0 |
| tesseract languages | PASS | 162 |
| graphviz | PASS | dot - graphviz version 2.42.4 (0) |
| chromium | FAIL (1) | /tmp/tbx/usr/lib/chromium/chromium: error while loading shared libraries: libpulsecommon-17.0.so: cannot open shared object file: No such file or directory |
| ffmpeg | PASS | ffmpeg version 7.1.6-0+deb13u1 Copyright (c) 2000-2026 the FFmpeg developers |
| sox | PASS | /tmp/tbx/usr/bin/sox:      SoX v14.4.2 |
| openscad | PASS | OpenSCAD version 2021.01 |
| gcc compile + run | PASS | gcc ok |
| cmake | PASS | cmake version 3.31.6 |
| git | PASS | git version 2.47.3 |
| ripgrep | PASS | ripgrep 14.1.1 |
| java 21 | PASS | openjdk version "21.0.13.1" 2026-11-17 |
| ruby | PASS | ruby 3.3.14 (2026-11-19 revision f4c37f481b) [x86_64-linux-gnu] |
| php | PASS | PHP 8.4.28 (cli) (built: Nov 18 2026 10:55:31) (NTS) |
| nginx | PASS | nginx version: nginx/1.26.3 |
| xvfb | PASS | use: X [:<display>] [option] |
| fonts | PASS | 2049 |

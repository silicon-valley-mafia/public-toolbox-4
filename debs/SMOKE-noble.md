# Smoke test (2026-12-11, Ubuntu 24.04.5 LTS, glibc 2.39)

Every set unpacked with `tools/unpack_debs.py` as a normal user into one prefix, then each check run once.

| check | result | first output line |
|---|---|---|
| pandoc | PASS | pandoc 3.1.3 |
| pandoc md to docx | PASS | docx ok |
| poppler pdftotext | PASS | pdftotext version 24.02.0 |
| qpdf | PASS | qpdf version 11.9.0 |
| tesseract | PASS | tesseract 5.3.4 |
| tesseract languages | PASS | List of available languages in "/tmp/tbx/usr/share/tesseract-ocr/5/tessdata/" (2): |
| imagemagick | PASS | Version: ImageMagick 6.9.12-98 Q16 x86_64 18038 https://legacy.imagemagick.org |
| graphviz | PASS | dot - graphviz version 2.43.0 (0) |
| wkhtmltopdf | PASS | wkhtmltopdf 0.12.6 |
| java 21 | PASS | openjdk version "21.0.13.1" 2026-11-17 |
| libreoffice txt to pdf | FAIL (1) | Unspecified Application Error |
| libreoffice version | FAIL (134) | terminate called after throwing an instance of 'com::sun::star::container::NoSuchElementException' |
| diag lo rc files (always FAIL, read the output) | FAIL (1) | drwxr-xr-x  5 tester tester 4096 Sep 28 08:35 .. |
| diag lo registry (always FAIL, read the output) | FAIL (1) | drwxr-xr-x 3 tester tester 4096 Dec 11 16:38 .. |
| libreoffice dangling links | PASS | 0 dangling |
| ffmpeg | PASS | ffmpeg version 6.1.1-3ubuntu5 Copyright (c) 2000-2023 the FFmpeg developers |
| ffmpeg encode mp4 | PASS | t.mp4 2862 bytes |
| gst-inspect | PASS | gst-inspect-1.0 version 1.24.2 |
| gcc | PASS | gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0 |
| gcc compile + run | FAIL (1) | collect2: error: ld returned 1 exit status |
| make | PASS | GNU Make 4.3 |
| git | PASS | git version 2.43.0 |
| curl | PASS | curl 8.5.0 (x86_64-pc-linux-gnu) libcurl/8.5.0 OpenSSL/3.0.13 zlib/1.3 brotli/1.1.0 zstd/1.5.5 libidn2/2.3.7 libpsl/0.21.2 (+libidn2/2.3.7) libssh/0.10.6/openssl/zlib nghttp2/1.59. |
| openssl | PASS | OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024) |
| Xvfb | PASS | Xvfb present |
| python3.12 headers | PASS | Python.h ok |
| font files | PASS | 142 |
| font families | PASS | 0 |
| pdftex | PASS | pdfTeX 3.141592653-2.6-1.40.25 (TeX Live 2023/Debian) |
| xetex | PASS | XeTeX 3.141592653-2.6-0.999995 (TeX Live 2023/Debian) |
| luatex | PASS | This is LuaTeX, Version 1.17.0 (TeX Live 2023/Debian) |
| kpathsea | PASS | kpathsea version 6.3.5 |
| latexmk | PASS | Latexmk, John Collins, 31 Jan. 2024. Version 4.83 |
| tex_env.sh (file db + formats) | PASS | fmtutil fragments: 5 |
| pdflatex hello (formats built locally) | PASS | h.pdf 27983 bytes |

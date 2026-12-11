#!/usr/bin/env python3
"""Unpack Debian packages and run them WITHOUT root, apt or dpkg.

Usage:  python3 unpack_debs.py DEB_DIR PREFIX
        export PATH="PREFIX/bin:$PATH"      # then: iverilog, vvp, dot, ...

- Pure Python (ar + tar.xz/gz); .deb data is extracted under PREFIX.
- Absolute symlinks inside the packages are re-pointed into PREFIX.
- PREFIX/bin gets one small wrapper per program in PREFIX/usr/bin. The wrapper
  sets LD_LIBRARY_PATH only for that program (your other programs are not
  affected) and adds the paths Icarus/Graphviz need:
    iverilog -> -B PREFIX/usr/lib/x86_64-linux-gnu/ivl
    vvp      -> -M PREFIX/usr/lib/x86_64-linux-gnu/ivl
    dot etc. -> GVBINDIR=PREFIX/usr/lib/x86_64-linux-gnu/graphviz (plugin list made with dot -c)
- Run it again with another DEB_DIR and the same PREFIX to add more packages.
"""
import io, os, pathlib, stat, subprocess, sys, tarfile

ARCH = "x86_64-linux-gnu"


def ar_members(data):
    if data[:8] != b"!<arch>\n":
        raise SystemExit("not a .deb (ar) file")
    i = 8
    while i < len(data):
        h = data[i:i + 60]
        name = h[:16].decode().strip().rstrip("/")
        size = int(h[48:58])
        yield name, data[i + 60:i + 60 + size]
        i += 60 + size + (size & 1)


def zstd_decompress(data, what):
    """Ubuntu packages use zstd. Try: Python 3.14 compression.zstd, the zstandard module,
    a bundled tools/wheels/zstandard-*-cpXY-*.whl (no pip needed), then the zstd program."""
    try:
        from compression import zstd  # Python 3.14+
        return zstd.decompress(data)
    except ImportError:
        pass
    try:
        import zstandard
    except ImportError:
        zstandard = None
        tag = f"cp{sys.version_info.major}{sys.version_info.minor}"
        for w in sorted((pathlib.Path(__file__).resolve().parent / "wheels").glob(f"zstandard-*-{tag}-*.whl")):
            import tempfile, zipfile
            d = tempfile.mkdtemp(prefix="zstd-wheel-")
            zipfile.ZipFile(w).extractall(d)
            sys.path.insert(0, d)
            import zstandard
            break
    if zstandard is not None:
        return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(data)).read()
    import shutil
    exe = shutil.which("zstd") or shutil.which("unzstd")
    if exe:
        return subprocess.run([exe, "-dc"], input=data, capture_output=True, check=True).stdout
    raise SystemExit(f"{what}: zstd data - needs Python 3.14+, the zstandard module, "
                     f"tools/wheels/zstandard-*-cp{sys.version_info.major}{sys.version_info.minor}-*.whl or the zstd program")


def extract(deb, prefix):
    for name, body in ar_members(deb.read_bytes()):
        if not name.startswith("data.tar"):
            continue
        mode = "r:*"
        if name.endswith(".zst"):
            body, mode = zstd_decompress(body, deb.name), "r:"
        with tarfile.open(fileobj=io.BytesIO(body), mode=mode) as t:
            try:
                t.extractall(prefix, filter="tar")
            except TypeError:  # Python < 3.12
                t.extractall(prefix)


def fix_links(prefix):
    for root, dirs, files in os.walk(prefix):
        for n in dirs + files:
            p = pathlib.Path(root) / n
            if p.is_symlink():
                target = os.readlink(p)
                if target.startswith("/"):
                    inside = prefix / target.lstrip("/")
                    p.unlink()
                    p.symlink_to(os.path.relpath(inside, p.parent))


def fix_libreoffice_rc(prefix):
    """Ubuntu's LibreOffice rc files hard-code file:///usr/lib/libreoffice and
    file:///etc/libreoffice/registry; re-point them into PREFIX (else UNO throws DeploymentException)."""
    import glob
    import shutil
    # libreoffice-common's postinst (ucf) copies /usr/lib/libreoffice/share/.registry/main.xcd (and friends) to
    # /etc/libreoffice/registry/; a plain unpack never runs postinst, so the registry stays empty and soffice aborts
    # with NoSuchElementException (--version) / "Unspecified Application Error" (--convert-to).
    src = prefix / "usr/lib/libreoffice/share/.registry"
    dst = prefix / "etc/libreoffice/registry"
    if src.is_dir():
        for s in src.rglob("*"):
            if s.is_file():
                d = dst / s.relative_to(src)
                if not d.exists():
                    d.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(s, d)
    url = "file://" + str(prefix.resolve())
    for f in glob.glob(str(prefix / "usr/lib/libreoffice/program/*rc")) + glob.glob(str(prefix / "etc/libreoffice/*rc")):
        p = pathlib.Path(f)
        if p.is_symlink() or not p.is_file():
            continue
        text = p.read_text(errors="surrogateescape")
        new = text.replace("file:///usr/", url + "/usr/").replace("file:///etc/", url + "/etc/")
        if new != text:
            p.write_text(new, errors="surrogateescape")


def lib_dirs(prefix):
    """Library search path: the standard dirs, LibreOffice's program dir, and every first-level
    subfolder of usr/lib/<arch> that holds lib*.so* files (pulseaudio/, blas/, lapack/, ...)."""
    # LibreOffice's program dir goes FIRST: UNO looks for unorc next to wherever libuno_* was loaded
    # from, and Ubuntu also symlinks those libraries into usr/lib/<arch> (no unorc there).
    base = [prefix / "usr/lib/libreoffice/program", prefix / f"usr/lib/{ARCH}", prefix / f"lib/{ARCH}",
            prefix / "usr/lib"]
    arch = prefix / f"usr/lib/{ARCH}"
    extra = sorted({p.parent for p in arch.glob("*/lib*.so*")}) if arch.is_dir() else []
    return ":".join(str(d) for d in base + [d for d in extra if d not in base])


def prefer_host_libs(prefix, libs):
    """If a BUNDLED library needs a newer glibc than this host has, and the host has its own
    copy (same soname), move the bundled one to PREFIX/aside/ so the host copy is used.
    Repeats until ldd is clean or nothing more can be moved. No ldd -> no change."""
    import re, shutil
    elves = [p for d in ("usr/bin", f"usr/lib/{ARCH}") for p in (prefix / d).rglob("*")
             if p.is_file() and not p.is_symlink() and p.read_bytes()[:4] == b"\x7fELF"]
    host_dirs = [pathlib.Path(d) for d in (f"/lib/{ARCH}", f"/usr/lib/{ARCH}", "/lib64", "/usr/lib64")]
    moved = []
    for _ in range(6):
        bad = set()
        for e in elves:
            try:
                r = subprocess.run(["ldd", str(e)], capture_output=True, text=True,
                                   env={**os.environ, "LD_LIBRARY_PATH": libs}, timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                return moved
            for m in re.finditer(r"version `[^']+' not found \(required by (\S+)\)", r.stdout + r.stderr):
                p = pathlib.Path(m.group(1))
                if str(p).startswith(str(prefix)) and p.parent != prefix / "usr/bin" and ".so" in p.name:
                    bad.add(p)
        progress = False
        for p in bad:
            soname = p.name.split(".so")[0] + ".so." + p.name.split(".so.")[1].split(".")[0] if ".so." in p.name else p.name
            if not any((h / soname).exists() for h in host_dirs):
                continue
            aside = prefix / "aside"
            aside.mkdir(exist_ok=True)
            for q in list(p.parent.glob(soname + "*")):
                shutil.move(str(q), str(aside / q.name))
            moved.append(soname)
            progress = True
        elves = [e for e in elves if e.exists()]
        if not progress:
            break
    return moved


def fix_ld_scripts(prefix):
    """libc.so, libm.so ... are GNU ld text scripts naming absolute host paths (e.g.
    /usr/lib/x86_64-linux-gnu/libc_nonshared.a). Point each path that exists inside PREFIX there, so gcc links
    against the unpacked libc-dev; paths missing from PREFIX stay as they are (the host copy)."""
    import re
    fixed = []
    for d in (prefix / f"usr/lib/{ARCH}", prefix / f"lib/{ARCH}"):
        if not d.is_dir():
            continue
        for p in d.glob("*.so"):
            if p.is_symlink() or not p.is_file() or p.stat().st_size > 4096:
                continue
            head = p.read_bytes()[:4096]
            if b"GNU ld script" not in head and b"GROUP" not in head and b"INPUT" not in head:
                continue
            text = head.decode("utf-8", "surrogateescape")
            def repl(m):
                path = m.group(0)
                return str(prefix) + path if (prefix / path.lstrip("/")).exists() else path
            new = re.sub(r"(?<![\w./-])/(?:usr/)?lib(?:64|32)?/[\w./+-]+", repl, text)
            if new != text:
                p.write_text(new, errors="surrogateescape")
                fixed.append(p.name)
    return fixed


def fix_fontconfig(prefix):
    """The unpacked etc/fonts/fonts.conf lists the HOST font dirs (/usr/share/fonts ...) and a relative conf.d include:
    add the prefix font dir next to each host one and make the include absolute, so fontconfig (fc-list, LibreOffice,
    ImageMagick ...) sees the fonts that came with the sets as well as the system's."""
    fc = prefix / "etc/fonts/fonts.conf"
    if not fc.is_file() or fc.is_symlink():
        return False
    text = fc.read_text(errors="surrogateescape")
    if str(prefix) in text:
        return False
    new = text.replace("<dir>/usr/share/fonts</dir>",
                       f"<dir>/usr/share/fonts</dir>\n\t<dir>{prefix}/usr/share/fonts</dir>")
    new = new.replace("<dir>/usr/local/share/fonts</dir>",
                      f"<dir>/usr/local/share/fonts</dir>\n\t<dir>{prefix}/usr/local/share/fonts</dir>")
    new = new.replace('<include ignore_missing="yes">conf.d</include>',
                      f'<include ignore_missing="yes">{prefix}/etc/fonts/conf.d</include>')
    if new != text:
        fc.write_text(new, errors="surrogateescape")
    return new != text


def wrappers(prefix):
    bindir = prefix / "bin"
    bindir.mkdir(exist_ok=True)
    libs = lib_dirs(prefix)
    ivl = prefix / f"usr/lib/{ARCH}/ivl"
    gv = prefix / f"usr/lib/{ARCH}/graphviz"
    fc = prefix / "etc/fonts/fonts.conf"
    made = []
    for exe in sorted((prefix / "usr/bin").glob("*")):
        if not (exe.is_file() and os.access(exe, os.X_OK)):
            continue
        extra = {"iverilog": f'-B "{ivl}"', "vvp": f'-M "{ivl}"'}.get(exe.name, "")
        w = bindir / exe.name
        w.write_text("#!/bin/sh\n"
                     f'export LD_LIBRARY_PATH="{libs}${{LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}}"\n'
                     f'export GVBINDIR="{gv}"\n'
                     f'export pandoc_datadir="{prefix}/usr/share/pandoc"\n'
                     + (f'export FONTCONFIG_FILE="${{FONTCONFIG_FILE:-{fc}}}"\n' if fc.is_file() else "")
                     + f'exec "{exe}" {extra} "$@"\n')
        w.chmod(w.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        made.append(exe.name)
    if (bindir / "dot").exists() and gv.is_dir():
        subprocess.run([str(bindir / "dot"), "-c"], check=False)
    return made


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    debdir, prefix = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
    prefix.mkdir(parents=True, exist_ok=True)
    debs = sorted(debdir.glob("*.deb"))
    for d in debs:
        extract(d, prefix)
    fix_links(prefix)
    fix_libreoffice_rc(prefix)
    fix_fontconfig(prefix)
    fix_ld_scripts(prefix)
    libs = lib_dirs(prefix)
    moved = prefer_host_libs(prefix, libs)
    made = wrappers(prefix)
    print(f"unpacked {len(debs)} packages into {prefix}; {len(made)} programs in {prefix}/bin")
    if moved:
        print("using this system's copy of (bundled one needs a newer glibc): " + ", ".join(sorted(set(moved))))
    print(f'next: export PATH="{prefix}/bin:$PATH"')


if __name__ == "__main__":
    main()

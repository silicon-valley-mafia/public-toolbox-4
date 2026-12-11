#!/usr/bin/env python3
"""Download .deb closures for fetch/requests/<name>@<suite>.txt (run inside debian:<suite>).

Only request files whose suite equals $SUITE are handled. The closure is EVERY
package the request depends on (recursively, no recommends) except the C library
and non-library base tools - so it also runs on hosts that lack e.g. libexpat or
have an older libstdc++ - plus lines starting with '+' (always shipped). Output: debs/<name>-<suite>/
with the .deb files and MANIFEST.txt (sha256, bytes, file).
"""
import fnmatch, hashlib, os, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SUITE = os.environ["SUITE"]
# host C library + base tools that are never needed to RUN a program
SKIP = re.compile(r"^(libc6|libc-bin|libc-l10n|locales|debconf|debconf-2\.0|cdebconf|dpkg|perl-base|perl|"
                  r"perl-modules-.*|base-files|base-passwd|tar|coreutils|bash|dash|sensible-utils|"
                  r"init-system-helpers|adduser|passwd|login|lsb-base|sysvinit-utils|install-info|ucf|"
                  r"util-linux|mount|systemd|systemd-sysv|systemd-dev|dbus|dbus-bin|dbus-daemon|dbus-system-bus-common|dbus-session-bus-common|dbus-user-session|procps|readline-common|"
                  r"diffutils|findutils|grep|sed|gzip|hostname|ncurses-base|ncurses-bin|debianutils)$")
for req in sorted((ROOT / "fetch/requests").glob(os.environ.get("ONLY", "*") + f"@{SUITE}.txt")):
    name = req.stem.split("@")[0]
    if os.environ.get("SKIP_SETS") and fnmatch.fnmatch(name, os.environ["SKIP_SETS"]):
        continue
    lines = [l.split("#")[0].strip() for l in req.read_text().splitlines()]
    lines = [l for l in lines if l]
    always = [l[1:] for l in lines if l.startswith("+")]
    main = [l for l in lines if not l.startswith("+")]
    if os.environ.get("RESOLVE") == "empty-status":
        # apt's real resolver, as if NOTHING were installed: full closure, one provider per virtual pkg
        st = "/tmp/empty-dpkg-status"
        open(st, "a").close()
        sim = subprocess.run(["apt-get", "-o", f"Dir::State::status={st}", "install", "-s",
                              "--no-install-recommends", *main], capture_output=True, text=True)
        if sim.returncode:
            print(sim.stdout[-3000:], sim.stderr[-3000:])
            sim.check_returncode()
        names = {l.split()[1] for l in sim.stdout.splitlines() if l.startswith("Inst ")}
    else:
        dep = subprocess.run(["apt-cache", "depends", "--recurse", "--no-recommends", "--no-suggests",
                              "--no-conflicts", "--no-breaks", "--no-replaces", "--no-enhances", *main],
                             capture_output=True, text=True, check=True).stdout
        names = {l.strip() for l in dep.splitlines() if l and not l[0].isspace() and not l.startswith("<")}
    pkgs = sorted({n for n in names if not SKIP.match(n)} | set(always))
    out = ROOT / "debs" / f"{name}-{SUITE}"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.deb"):
        f.unlink()
    subprocess.run(["apt-get", "download", *pkgs], cwd=out, check=True)
    rows = [f"{hashlib.sha256(d.read_bytes()).hexdigest()}  {d.stat().st_size:>10}  {d.name}"
            for d in sorted(out.glob("*.deb"))]
    (out / "MANIFEST.txt").write_text(f"# {name} from Debian {SUITE}; requested: {' '.join(main)}\n"
                                     "# sha256  bytes  file\n" + "\n".join(rows) + "\n")
    print(f"{name}-{SUITE}: {len(rows)} packages")

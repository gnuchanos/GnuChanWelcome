#!/usr/bin/env python3
"""Build, test, and install GnuChanWelcome without GNU Make."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROGRAM = "GnuChanWelcome"
BUILD_DIR = ROOT / "build"
TARGET = BUILD_DIR / PROGRAM
SOURCES = [ROOT / "src" / "main.c", ROOT / "src" / "gnuchan_lang.c"]


def run(cmd, *, cwd=ROOT, env=None, check=True, capture=False):
    if isinstance(cmd, str):
        printable = cmd
        args = shlex.split(cmd)
    else:
        printable = " ".join(shlex.quote(str(c)) for c in cmd)
        args = [str(c) for c in cmd]
    print("+", printable, flush=True)
    result = subprocess.run(args, cwd=cwd, env=env, check=False,
                            text=True, capture_output=capture)
    if check and result.returncode != 0:
        if capture:
            if result.stdout:
                sys.stdout.write(result.stdout)
            if result.stderr:
                sys.stderr.write(result.stderr)
        raise SystemExit(result.returncode)
    return result


def pkg_flags():
    pkg = os.environ.get("PKG_CONFIG", "pkg-config")
    cflags = subprocess.check_output([pkg, "--cflags", "x11", "xft"], text=True)
    libs = subprocess.check_output([pkg, "--libs", "x11", "xft"], text=True)
    return shlex.split(cflags.strip()), shlex.split(libs.strip())


def build():
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    cc = os.environ.get("CC", "cc")
    cflags = shlex.split(os.environ.get("CFLAGS", "-O2"))
    cppflags, libs = pkg_flags()
    cmd = [cc, *cppflags, *cflags, "-std=c99", "-Wall", "-Wextra", "-Wpedantic",
           *[str(s) for s in SOURCES], "-o", str(TARGET), *libs]
    run(cmd)
    return TARGET


def test():
    build()
    run(["sh", "tests/test_cli.sh"])
    run(["sh", "tests/test_install.sh"])


def install():
    build()
    prefix = Path(os.environ.get("PREFIX", "/usr/local"))
    destdir_env = os.environ.get("DESTDIR", "/") or "/"
    destdir = Path(destdir_env)
    sysconfdir = Path(os.environ.get("SYSCONFDIR", "/etc"))
    if not sysconfdir.is_absolute():
        sysconfdir = Path("/") / sysconfdir
    root = destdir / prefix.relative_to(prefix.anchor) if str(destdir) != "/" else prefix
    etc_root = destdir / sysconfdir.relative_to(sysconfdir.anchor) if str(destdir) != "/" else sysconfdir
    bin_target = root / "bin" / PROGRAM
    app_target = root / "share" / "applications" / "gnuchan-welcome.desktop"
    autostart_target = etc_root / "xdg" / "autostart" / "gnuchan-welcome.desktop"
    for dst, src, mode in [
        (bin_target, TARGET, 0o755),
        (app_target, ROOT / "gnuchan-welcome.desktop", 0o644),
        (autostart_target, ROOT / "autostart" / "gnuchan-welcome.desktop", 0o644),
    ]:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        dst.chmod(mode)
        print(f"Installed {dst}", flush=True)


def uninstall():
    prefix = Path(os.environ.get("PREFIX", "/usr/local"))
    destdir_env = os.environ.get("DESTDIR", "/") or "/"
    destdir = Path(destdir_env)
    sysconfdir = Path(os.environ.get("SYSCONFDIR", "/etc"))
    if not sysconfdir.is_absolute():
        sysconfdir = Path("/") / sysconfdir
    root = destdir / prefix.relative_to(prefix.anchor) if str(destdir) != "/" else prefix
    etc_root = destdir / sysconfdir.relative_to(sysconfdir.anchor) if str(destdir) != "/" else sysconfdir
    for path in [
        root / "bin" / PROGRAM,
        root / "share" / "applications" / "gnuchan-welcome.desktop",
        etc_root / "xdg" / "autostart" / "gnuchan-welcome.desktop",
    ]:
        try:
            path.unlink()
            print(f"Removed {path}", flush=True)
        except FileNotFoundError:
            pass


def clean():
    shutil.rmtree(BUILD_DIR, ignore_errors=True)
    print(f"Removed {BUILD_DIR}", flush=True)


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else "build"
    actions = {"build", "test", "install", "uninstall", "clean", "run"}
    if action not in actions:
        print(f"Usage: {Path(__file__).name} [{'|'.join(sorted(actions))}]", file=sys.stderr)
        return 2
    if action == "build":
        build()
    elif action == "test":
        test()
    elif action == "install":
        install()
    elif action == "uninstall":
        uninstall()
    elif action == "clean":
        clean()
    elif action == "run":
        run([str(build())], check=False)
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PREFIX=${PREFIX:-/usr/local}
SYSCONFDIR=${SYSCONFDIR:-/etc}
DESTDIR=${DESTDIR:-/}

PREFIX="$PREFIX" SYSCONFDIR="$SYSCONFDIR" DESTDIR="$DESTDIR" \
  python3 "$ROOT/makefile.py" uninstall

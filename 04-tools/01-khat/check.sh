#!/bin/sh
# This verifier does not install anything or modify settings.
set -eu

fail() {
    printf '%s\n' "$1" 'Guide: 04-tools/01-khat/README.md' >&2
    exit 1
}

command -v khat >/dev/null 2>&1 ||
    fail 'Khat was not found on PATH. No bundled installer is published yet.'
reported=$(khat --version 2>/dev/null) ||
    fail 'Khat is on PATH, but khat --version did not succeed.'
major=$(printf '%s\n' "$reported" | LC_ALL=C awk '
    NR == 1 && $0 ~ /^[Kk][Hh][Aa][Tt] [0-9]+\.[0-9]+\.[0-9]+$/ {
        split($2, p, ".")
        sub(/^0+/, "", p[1])
        major = p[1] == "" ? "0" : p[1]
    }
    END { if (NR != 1 || major == "") exit 1; print major }
') || fail 'Could not recognize the Khat release version; expected KHAT X.Y.Z.'
[ "$major" != 0 ] || fail 'Khat 1.0.0 or newer is required.'
printf 'Found %s. Nothing was installed or changed.\n' "$reported"

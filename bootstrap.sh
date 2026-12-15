#!/bin/bash
# NoNavar public entry point; no Git, account, or permanent checkout needed.
set -euo pipefail
fail() { printf 'NoNavar: %s\n' "$*" >&2; exit 1; }
[[ "$(uname -s)/$(uname -m)" == Darwin/arm64 ]] || fail "Open Terminal on an Apple Silicon Mac to install."
[[ $# -le 1 ]] || fail "Choose one installation scope."
scope=${1:-all}
case "$scope" in
  all|base|dev|boosters|tools) ;;
  base/*|dev/*|boosters/*|tools/*)
    [[ "${scope#*/}" =~ ^[a-z][a-z0-9-]*$ ]] || fail "Unknown installation scope: $scope"
    ;;
  *) fail "Unknown installation scope: $scope" ;;
esac
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
/usr/bin/curl -fSL --retry 2 -o "$work/nonavar.tar.gz" https://github.com/pouyaxbr/nonavar/archive/refs/tags/v1.0.0.tar.gz
mkdir "$work/source"
/usr/bin/tar -xzf "$work/nonavar.tar.gz" --strip-components=1 -C "$work/source"
[[ -r "$work/source/scripts/install.sh" ]] || fail "The download did not contain the installer."
if [[ "$scope" == */* ]]; then
  /bin/bash "$work/source/scripts/install.sh" plan "$scope" >/dev/null || fail "Unknown installation scope: $scope"
fi
if [[ ! -x /opt/homebrew/bin/brew ]] && ! command -v brew >/dev/null 2>&1; then
  installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)
  /bin/bash -c "$installer" </dev/tty
fi
if [[ -x /opt/homebrew/bin/brew ]]; then
  brew_env=$(/opt/homebrew/bin/brew shellenv)
  eval "$brew_env"
fi
cd "$work/source"
/bin/bash ./scripts/install.sh start "$scope" </dev/tty

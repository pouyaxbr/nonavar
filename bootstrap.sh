#!/bin/bash
# NoNavar public entry point; no Git, account, or permanent checkout needed.
set -euo pipefail
fail() { printf 'NoNavar: %s\n' "$*" >&2; exit 1; }
platform=
brew_default=
case "$(uname -s)/$(uname -m)" in
  Darwin/arm64) platform=darwin-arm64; brew_default=/opt/homebrew/bin/brew ;;
  Linux/x86_64)
    if grep -Eq '^ID=("debian"|debian)$' /etc/os-release &&
       grep -Eq '^VERSION_ID=("13"|13)$' /etc/os-release; then
      platform=linux-x86_64; brew_default=/home/linuxbrew/.linuxbrew/bin/brew
    fi
    ;;
esac
[[ -n "$platform" ]] || fail "Installation supports Apple Silicon macOS and Debian 13 (x86_64)."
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
/usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --retry 2 --connect-timeout 15 --max-time 120 \
  -o "$work/nonavar.tar.gz" https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-setup.tar.gz
if [[ "$platform" == darwin-arm64 ]]; then
  actual=$(/usr/bin/shasum -a 256 "$work/nonavar.tar.gz" | awk '{print $1}')
else
  actual=$(/usr/bin/sha256sum "$work/nonavar.tar.gz" | awk '{print $1}')
fi
[[ "$actual" == "ca2e08365886d9448384b192b51dc5a9c031f88b4c31e760a4ccb190475c5f67" ]] || fail "NoNavar installer archive checksum mismatch."
mkdir "$work/source"
/usr/bin/tar -xzf "$work/nonavar.tar.gz" --strip-components=1 -C "$work/source"
[[ -r "$work/source/scripts/install.sh" ]] || fail "The download did not contain the installer."
if [[ "$scope" == */* ]]; then
  if [[ "$platform" == linux-x86_64 ]]; then
    /bin/bash "$work/source/scripts/install.sh" plan "$scope" >/dev/null
  else
    /bin/bash "$work/source/scripts/install.sh" plan "$scope" >/dev/null || fail "Unknown installation scope: $scope"
  fi
fi
if [[ "$platform" != linux-x86_64 || ( "${scope%%/*}" != tools && "$scope" != dev/docker && "$scope" != base/ghostty ) ]]; then
  if [[ ! -x "$brew_default" ]] && ! command -v brew >/dev/null 2>&1; then
    if [[ "$platform" == linux-x86_64 ]]; then
      for dependency in gcc make ps curl file git; do
        command -v "$dependency" >/dev/null 2>&1 ||
          fail "Homebrew prerequisites missing. Install Debian packages build-essential procps curl file git, then retry."
      done
    fi
    installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)
    /bin/bash -c "$installer" </dev/tty
  fi
  if [[ -x "$brew_default" ]]; then
    brew_env=$("$brew_default" shellenv)
    eval "$brew_env"
  fi
fi
cd "$work/source"
/bin/bash ./scripts/install.sh start "$scope" </dev/tty

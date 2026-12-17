#!/bin/bash
# Install a pinned release, or refresh a recognized NoNavar package in place.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
fail() { printf 'Khat: %s\n' "$*" >&2; exit 1; }
case "$(uname -s)/$(uname -m)" in
  Darwin/arm64) platform=darwin-arm64; asset_platform=macos-arm64 ;;
  Linux/x86_64) platform=linux-x86_64; asset_platform=linux-x86_64 ;;
  *) fail 'No package for this operating system and architecture.' ;;
esac
export PATH="$PATH:$HOME/.local/bin"
if ! row=$(LC_ALL=C awk -v platform="$platform" '
  NF && $1 !~ /^#/ {
    if (NF != 4 || ($1 != "darwin-arm64" && $1 != "linux-x86_64") || seen[$1]++) exit 2
    if ($1 == platform) { print $2, $3, $4 }
  }
' "$here/release.tsv"); then
  fail 'Invalid or duplicate release record.'
fi
if [[ -z "$row" ]]; then
  printf 'No Khat package has been published for %s.\n' "$platform" >&2
  exit 4
fi
read -r tag asset digest extra <<< "$row"
[[ "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && "$asset" =~ ^khat-v([0-9]+\.[0-9]+\.[0-9]+)-${asset_platform}\.tar\.gz$ ]] || fail "Invalid release or package name."
khat_version=${BASH_REMATCH[1]}
package="khat-v$khat_version"
[[ "$digest" =~ ^[0-9a-f]{64}$ && -z "$extra" ]] || fail "Invalid release record."
if [[ "$platform" == linux-x86_64 ]]; then
  python=${KHAT_PYTHON:-python3}
  "$python" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1 ||
    fail 'Python 3.9 or later is required. Install python3 on Debian, then retry.'
fi
local_bin="$HOME/.local/bin"
base="$HOME/.local/opt/nonavar-khat"
prefix="$base/$package"
launcher="$local_bin/khat"
[[ ! -L "$base" && ! -L "$local_bin" && ! -L "$prefix" ]] || fail "Install destination is a symlink."
launcher_text() { printf '#!/bin/sh\nexec "$HOME/.local/opt/nonavar-khat/%s/bin/khat" "$@"\n' "$package"; }
managed=0
if [[ -f "$launcher" && ! -L "$launcher" ]] && cmp -s "$launcher" <(launcher_text); then
  managed=1
elif "$here/check.sh" 2>/dev/null; then
  exit 0
elif [[ -e "$launcher" || -L "$launcher" ]]; then
  fail "Existing launcher was left unchanged: $launcher"
fi
mkdir -p -- "$base"
lock="$base/.install.lock"
mkdir -- "$lock" 2>/dev/null || fail "An installation is already in progress."
work= backup=
cleanup() {
  if [[ -n "$backup" && -d "$backup/$package" && ! -e "$prefix" && ! -L "$prefix" ]]; then
    mv -- "$backup/$package" "$prefix"
  fi
  if [[ -n "$work" ]]; then rm -rf -- "$work"; fi
  rmdir -- "$lock"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
existing=
if [[ -e "$prefix" || -L "$prefix" ]]; then
  [[ -d "$prefix" && ! -L "$prefix" && -f "$prefix/.release-sha256" && ! -L "$prefix/.release-sha256" ]] ||
    fail "Existing install was left unchanged: $prefix"
  existing=$(cat "$prefix/.release-sha256")
  if [[ "$existing" != "$digest" ]]; then
    case "$platform/$khat_version/$existing" in
      darwin-arm64/2.0.0/2872029868eb45401119d7ce2219b3f1469be8304d06348deed5515872b8d437|linux-x86_64/2.0.0/2cbb692c66f484759b06bc1043d24456e5555c8b47f056a36d996b33701e7e20|darwin-arm64/2.0.0/16c01e8a8f254773b815b2278f6b0c361e263b3cbe97fe7b31211a4486fe02a7|linux-x86_64/2.0.0/05b693d4ec96cdfcc53395245db849e22fba7884df69019183c121f8aedf6875) ;;
      *) fail "Existing install was left unchanged: $prefix" ;;
    esac
  fi
fi
if [[ "$existing" != "$digest" ]]; then
  work=$(mktemp -d "$base/.download.XXXXXXXX")
  /usr/bin/curl -q -fSL --proto '=https' --proto-redir '=https' --retry 2 -o "$work/$asset" "https://github.com/pouyaxbr/nonavar/releases/download/$tag/$asset"
  if [[ "$platform" == linux-x86_64 ]]; then
    actual=$(sha256sum "$work/$asset" | awk '{print $1}')
  else
    actual=$(shasum -a 256 "$work/$asset" | awk '{print $1}')
  fi
  [[ "$actual" == "$digest" ]] || fail "Checksum mismatch. Nothing was activated."
  /usr/bin/tar -tzf "$work/$asset" | awk '$0 !~ /^khat(\/|$)/ || $0 ~ /(^|\/)\.\.(\/|$)/ { bad=1 } END { exit bad }' || fail "Unexpected archive paths."
  /usr/bin/tar -tvzf "$work/$asset" | awk '$0 !~ /^[-d]/ { bad=1 } END { exit bad }' || fail "Unexpected links in archive."
  /usr/bin/tar -xzf "$work/$asset" -C "$work"
  [[ -x "$work/khat/bin/khat" && -d "$work/khat/THIRD_PARTY" ]] || fail "Incomplete Khat package."
  [[ "$("$work/khat/bin/khat" --version)" == "KHAT $khat_version" ]] || fail "Unexpected Khat release version."
  printf '%s\n' "$digest" > "$work/khat/.release-sha256"
  if [[ -n "$existing" ]]; then
    [[ -d "$prefix" && ! -L "$prefix" && ! -L "$prefix/.release-sha256" &&
       "$(cat "$prefix/.release-sha256")" == "$existing" ]] || fail "Install destination changed; try again."
    backup=$(mktemp -d "$base/.previous-$package.XXXXXXXX")
    mv -- "$prefix" "$backup/$package"
  fi
  [[ ! -e "$prefix" && ! -L "$prefix" ]] || fail "Install destination changed; try again."
  mv -- "$work/khat" "$prefix"
fi
mkdir -p -- "$local_bin"
if [[ "$managed" -eq 1 ]]; then
  [[ -f "$launcher" && ! -L "$launcher" ]] && cmp -s "$launcher" <(launcher_text) ||
    fail "Existing launcher was left unchanged: $launcher"
else
  (umask 022; set -o noclobber; launcher_text > "$launcher")
  chmod +x "$launcher"
fi
"$launcher" --version

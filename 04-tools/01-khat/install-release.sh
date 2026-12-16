#!/bin/bash
# Uses a pinned GitHub release. Nothing overwrites an existing user launcher.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
fail() { printf 'Khat: %s\n' "$*" >&2; exit 1; }
case "$(uname -s)/$(uname -m)" in
  Darwin/arm64) platform=darwin-arm64; asset_platform=macos-arm64 ;;
  Linux/x86_64) platform=linux-x86_64; asset_platform=linux-x86_64 ;;
  *) fail 'No package for this operating system and architecture.' ;;
esac
export PATH="$PATH:$HOME/.local/bin"
if "$here/check.sh" 2>/dev/null; then exit 0; fi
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
[[ ! -e "$launcher" && ! -L "$launcher" ]] || fail "Existing launcher was left unchanged: $launcher"
if [[ ! -e "$prefix" ]]; then
  mkdir -p -- "$base"
  work=$(mktemp -d "$base/.download.XXXXXXXX")
  trap 'rm -rf -- "$work"' EXIT
  /usr/bin/curl -fSL --retry 2 -o "$work/$asset" "https://github.com/pouyaxbr/nonavar/releases/download/$tag/$asset"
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
  [[ ! -e "$prefix" && ! -L "$prefix" ]] || fail "Install destination changed; try again."
  mv "$work/khat" "$prefix"
else
  [[ -f "$prefix/.release-sha256" && "$(cat "$prefix/.release-sha256")" == "$digest" ]] || fail "Existing install was left unchanged: $prefix"
fi
mkdir -p -- "$local_bin"
(umask 022; set -o noclobber; printf '#!/bin/sh\nexec "$HOME/.local/opt/nonavar-khat/%s/bin/khat" "$@"\n' "$package" > "$launcher")
chmod +x "$launcher"
"$launcher" --version

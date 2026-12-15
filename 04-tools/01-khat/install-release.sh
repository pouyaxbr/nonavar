#!/bin/bash
# Uses a pinned GitHub release. Nothing overwrites an existing user launcher.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
export PATH="$PATH:$HOME/.local/bin"
if "$here/check.sh" 2>/dev/null; then exit 0; fi
fail() { printf 'Khat: %s\n' "$*" >&2; exit 1; }
row=$(awk 'NF && $1 !~ /^#/ { print }' "$here/release.tsv")
if [[ -z "$row" ]]; then printf 'Khat package is not available yet.\n' >&2; exit 4; fi
[[ "$row" != *$'\n'* ]] || fail "Expected one pinned release."
read -r tag asset digest extra <<< "$row"
[[ "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && "$asset" =~ ^khat-v([0-9]+\.[0-9]+\.[0-9]+)-macos-arm64\.tar\.gz$ ]] || fail "Invalid release or package name."
khat_version=${BASH_REMATCH[1]}
package="khat-v$khat_version"
[[ "$digest" =~ ^[0-9a-f]{64}$ && -z "$extra" ]] || fail "Invalid release record."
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
  actual=$(shasum -a 256 "$work/$asset" | awk '{print $1}')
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

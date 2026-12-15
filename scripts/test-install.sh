#!/usr/bin/env bash
# Offline smoke tests. Fake Homebrew and OS checks never touch the machine.
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/home"
export PATH="$tmp/bin:$PATH" HOME="$tmp/home" XDG_CONFIG_HOME="$tmp/test config"
export NONAVAR_TEST_LOG="$tmp/brew.log"
cat > "$tmp/bin/uname" <<'MOCK'
#!/usr/bin/env bash
case "$1" in -s) echo Darwin;; -m) echo arm64;; *) exit 2;; esac
MOCK
cat > "$tmp/bin/brew" <<'MOCK'
#!/usr/bin/env bash
set -eu
if [[ "$1" == --version ]]; then printf 'Homebrew test\n'; exit 0; fi
[[ $# -eq 4 && "$1 $2 $3" == 'bundle install --no-upgrade' ]]
printf '%s\n' "${4##*/}" >> "$NONAVAR_TEST_LOG"
cat -- "${4#--file=}" >> "$NONAVAR_TEST_LOG"
MOCK
cat > "$tmp/bin/khat" <<'MOCK'
#!/usr/bin/env bash
[[ "$1" == --version ]] || exit 2
if [[ ${NONAVAR_TEST_NO_KHAT:-0} == 1 ]]; then exit 1; fi
echo 'KHAT 1.0.0'
MOCK
chmod +x "$tmp/bin/"*
cd "$tmp"
"$repo/scripts/install.sh" > "$tmp/default-plan"
diff -u <(grep '^\[' "$tmp/default-plan") <(printf '%s\n' '[01-base]' '[02-dev-essentials]' '[03-boosters]' '[04-tools]')
grep -q '01-khat' "$tmp/default-plan"
! grep -q '^    cask "docker-desktop"' "$tmp/default-plan"
"$repo/01-base/install" plan ghostty > "$tmp/ghostty-plan"
grep -q '^    cask "ghostty"' "$tmp/ghostty-plan"
! grep -q 'maple-mono' "$tmp/ghostty-plan"
"$repo/01-base/install" plan fonts-and-icons > "$tmp/fonts-plan"
"$repo/01-base/install" plan maple-mono > "$tmp/fonts-old-plan"
diff -u <(tail -n +2 "$tmp/fonts-plan") <(tail -n +2 "$tmp/fonts-old-plan")
"$repo/01-base/install" plan fonts > "$tmp/fonts-alias-plan"
diff -u <(tail -n +2 "$tmp/fonts-plan") <(tail -n +2 "$tmp/fonts-alias-plan")
grep -q 'cask "font-maple-mono-nf"' "$tmp/fonts-plan"
test ! -e "$XDG_CONFIG_HOME" && test ! -e "$NONAVAR_TEST_LOG"

"$repo/03-boosters/install" setup delta > "$tmp/delta"
grep -q 'brew "git-delta"' "$NONAVAR_TEST_LOG"
! grep -q 'brew "atuin"' "$NONAVAR_TEST_LOG"
test ! -e "$XDG_CONFIG_HOME"
: > "$NONAVAR_TEST_LOG"
"$repo/scripts/install.sh" setup all > "$tmp/all"
diff -u <(grep '\.Brewfile$' "$NONAVAR_TEST_LOG") <(printf '%s\n' base.Brewfile dev.Brewfile boosters.Brewfile)
! grep -q 'docker-desktop' "$NONAVAR_TEST_LOG"
grep -q '\[04-tools\]' "$tmp/all"
test -e "$XDG_CONFIG_HOME/nonavar/load.zsh"
test -e "$XDG_CONFIG_HOME/nonavar/ghostty.config"
test -e "$XDG_CONFIG_HOME/nonavar/9900-zsh-highlighting.zsh"
test -e "$XDG_CONFIG_HOME/nonavar/0301-zoxide.zsh"
test ! -e "$HOME/.zshrc"
"$repo/scripts/install.sh" apply all >/dev/null

printf '# preserved local edit\n' >> "$XDG_CONFIG_HOME/nonavar/starship.toml"
: > "$NONAVAR_TEST_LOG"
if "$repo/scripts/install.sh" setup base >"$tmp/conflict" 2>&1; then
  printf 'Conflicting user config was not caught.\n' >&2
  exit 1
fi
grep -q 'already differs' "$tmp/conflict"
grep -q '^# preserved local edit$' "$XDG_CONFIG_HOME/nonavar/starship.toml"
test ! -s "$NONAVAR_TEST_LOG"

"$repo/02-dev-essentials/install" install docker >/dev/null
grep -q 'cask "docker-desktop"' "$NONAVAR_TEST_LOG"
! grep -q 'node@24' "$NONAVAR_TEST_LOG"

status=0
NONAVAR_TEST_NO_KHAT=1 "$repo/04-tools/install" install khat >"$tmp/tools" 2>&1 || status=$?
test "$status" -eq 3
grep -q 'separate setup' "$tmp/tools"
if "$repo/01-base/install" plan nonexistent >/dev/null 2>&1; then exit 1; fi
# Explicit start links both startup files and preserves their previous bytes.
ghost="$HOME/Library/Application Support/com.mitchellh.ghostty/config.ghostty"
mkdir -p "${ghost%/*}"
printf 'cursor-style = underline\n' > "$ghost"
printf 'export KEEP_ME=yes\n' > "$HOME/.zshrc"
printf 'cursor-style = underline\n' > "$tmp/ghost.before"
printf 'export KEEP_ME=yes\n' > "$tmp/zsh.before"
# Restore the synthetic staged template after testing the conflict above.
cp "$XDG_CONFIG_HOME/nonavar/starship.toml" "$tmp/starship.before"
: > "$NONAVAR_TEST_LOG"
"$repo/scripts/install.sh" start > "$tmp/start"
grep -q '^cask "docker-desktop"$' "$NONAVAR_TEST_LOG"
diff -u <(grep '\.Brewfile$' "$NONAVAR_TEST_LOG") <(printf '%s\n' base.Brewfile dev.Brewfile boosters.Brewfile)
grep -Fx "config-file = $XDG_CONFIG_HOME/nonavar/ghostty.config" "$ghost"
grep -Fx 'export KEEP_ME=yes' "$HOME/.zshrc"
bash -n "$HOME/.zshrc"
cmp "$tmp/zsh.before" "$HOME"/.zshrc.nonavar-backup.*
cmp "$tmp/starship.before" "$XDG_CONFIG_HOME/nonavar"/starship.toml.nonavar-backup.*
cmp "$repo/01-base/05-starship/config/starship.toml" "$XDG_CONFIG_HOME/nonavar/starship.toml"
cmp "$tmp/ghost.before" "$ghost".nonavar-backup.*
cp "$ghost" "$tmp/ghost.after"
cp "$HOME/.zshrc" "$tmp/zsh.after"
"$repo/scripts/install.sh" start >/dev/null
cmp "$tmp/zsh.after" "$HOME/.zshrc"
cmp "$tmp/ghost.after" "$ghost"
test "$(find "$HOME" -name '*.nonavar-backup.*' | wc -l | tr -d ' ')" = 2
mkdir -p "$tmp/symlink-home"
ln -s "$tmp/zsh.before" "$tmp/symlink-home/.zshrc"
: > "$NONAVAR_TEST_LOG"
if HOME="$tmp/symlink-home" "$repo/01-base/install" start zsh > "$tmp/unsafe" 2>&1; then exit 1; fi
grep -q 'Startup path is a symlink' "$tmp/unsafe"
test ! -s "$NONAVAR_TEST_LOG"
printf 'PASS: start keeps originals, backs up, avoids duplicate links, and rejects symlinks.\n'
printf 'PASS: read-only plan, leaf scope, ordered stations, no overwrite, opt-in Docker, missing Khat reported.\n'

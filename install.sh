#!/usr/bin/env bash
# NoNavar: select a station, install missing packages and/or stage opt-in config.
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
target="${XDG_CONFIG_HOME:-$HOME/.config}/nonavar"

usage() {
  cat <<'HELP'
Usage: ./install.sh <plan|install|apply|setup> [base|dev|boosters|docker|all]

  plan      Print the packages and managed config files; write nothing.
  install   Install missing tools with Homebrew Bundle; no broad upgrade.
  apply     Copy config templates to the NoNavar directory only.
  setup     Install packages and copy templates. Does not enable the config.

Default station: all (base, dev, boosters). Docker is separate.
The KHAT guide is in 04-tools/01-khat; there is no KHAT installer yet.
HELP
}
fail() { printf 'NoNavar: %s\n' "$*" >&2; exit 1; }
[[ $# -ge 1 && $# -le 2 ]] || { usage; exit 2; }
case "$1" in -h|--help|help) usage; exit 0;; esac
action=$1
case "$action" in plan|install|apply|setup) ;; *) usage; exit 2;; esac
station=${2:-all}
case "$station" in all) modules=(base dev boosters);; base|dev|boosters|docker) modules=("$station");; *) usage; exit 2;; esac

manifests=()
templates=()
for m in "${modules[@]}"; do
  case "$m" in
    base)
      manifests+=(01-base/Brewfile)
      templates+=(01-base/config/base.zsh 01-base/config/starship.toml 01-base/config/ghostty.config)
      ;;
    dev)
      manifests+=(02-dev-essentials/Brewfile)
      templates+=(02-dev-essentials/config/dev.zsh)
      ;;
    boosters)
      manifests+=(03-boosters/Brewfile)
      templates+=(03-boosters/config/boosters.zsh)
      ;;
    docker)
      manifests+=(02-dev-essentials/Brewfile.docker)
      ;;
  esac
done
if (("${#templates[@]}")); then templates=(01-base/config/load.zsh "${templates[@]}"); fi

if [[ "$action" == plan ]]; then
  for f in "${manifests[@]}"; do printf '\n%s\n' "$f"; /bin/cat "$root/$f"; done
  if (("${#templates[@]}")); then
    printf '\nConfig destination: %s\n' "$target"
    for f in "${templates[@]}"; do printf '  %s\n' "${f##*/}"; done
  fi
  exit 0
fi

[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || fail 'First release: Apple Silicon macOS only. plan works anywhere.'

preflight_templates() {
  [[ ! -L "$target" ]] || fail "Config directory is a symlink: $target"
  local f path
  for f in "${templates[@]}"; do
    path="$target/${f##*/}"
    [[ ! -L "$path" ]] || fail "Refusing to overwrite symlink: $path"
    if [[ -e "$path" ]] && ! cmp -s "$root/$f" "$path"; then
      fail "Config already differs; keep it or merge the new template yourself: $path"
    fi
  done
}
if [[ "$action" == apply || "$action" == setup ]] && (("${#templates[@]}")); then
  preflight_templates
fi

if [[ "$action" == install || "$action" == setup ]]; then
  if command -v brew >/dev/null 2>&1; then brew_bin=$(command -v brew)
  elif [[ -x /opt/homebrew/bin/brew ]]; then brew_bin=/opt/homebrew/bin/brew
  else fail 'Install Homebrew first: https://brew.sh/'; fi
  for f in "${manifests[@]}"; do
    "$brew_bin" bundle install --no-upgrade --file="$root/$f"
  done
fi

if [[ "$action" == apply || "$action" == setup ]]; then
  if (("${#templates[@]}")); then
    preflight_templates
    mkdir -p -- "$target"
    for f in "${templates[@]}"; do
      path="$target/${f##*/}"
      if [[ ! -e "$path" ]]; then
        # Noclobber also protects a file created after the preflight.
        (umask 022; set -o noclobber; /bin/cat "$root/$f" > "$path")
      fi
    done
    printf '\nTemplates copied to %s. Your shell and Ghostty settings have not changed.\n' "$target"
    printf 'Open the station README to enable the features you want.\n'
  else
    printf 'No NoNavar config files are needed for Docker.\n'
  fi
fi

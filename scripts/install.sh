#!/usr/bin/env bash
# One engine, four stations, numbered leaves. Only start links user config.
set -euo pipefail
export LC_ALL=C

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
target="${XDG_CONFIG_HOME:-$HOME/.config}/nonavar"
bound=
if [[ ${1:-} == --module ]]; then
  [[ $# -ge 2 ]] || { printf 'Missing module.\n' >&2; exit 2; }
  bound=$2
  shift 2
fi
usage() {
  cat <<'HELP'
Start from the NoNavar folder:
  ./scripts/install.sh <plan|install|apply|setup|start> [base|dev|boosters|tools|all]
  ./scripts/install.sh <plan|install|apply|setup|start> <station>/<tool>

Station entry points:
  ./01-base/install [plan|install|apply|setup|start] [tool]
  ./02-dev-essentials/install [plan|install|apply|setup|start] [tool]
  ./03-boosters/install [plan|install|apply|setup|start] [tool]
  ./04-tools/install [plan|install|apply|setup|start] [tool]

  plan      Show the selection and config paths without writing anything.
  install   Install missing Brew packages; verify any separate/manual tools.
  apply     Copy opt-in config files without touching personal config.
  setup     Install, verify and stage each selected station in order.
  start     Run setup and connect user config, keeping a backup.

No action means plan. All uses base → dev → boosters → tools.
start includes Docker Desktop; plan lists it as a start-only package.
Other actions include Docker only for an explicit dev/docker selection.
HELP
}
fail() { printf 'NoNavar: %s\n' "$*" >&2; exit 1; }
usage_error() { usage >&2; exit 2; }
[[ $# -le 2 ]] || usage_error
action=${1:-plan}
case "$action" in -h|--help|help) usage; exit 0;; plan|install|apply|setup|start) ;; *) usage_error;; esac
connect=0
if [[ "$action" == start ]]; then connect=1; action=setup; fi
arg=${2:-}
if [[ -n "$bound" ]]; then
  [[ "$arg" != */* ]] || usage_error
  selector="$bound${arg:+/$arg}"
else
  selector=${arg:-all}
fi
[[ "$selector" != docker ]] || selector=dev/docker
module=${selector%%/*}
pick=
if [[ "$selector" == */* ]]; then
  pick=${selector#*/}
  # Keep the original font selector working after the folder rename.
  if [[ "$module/$pick" == base/maple-mono || "$module/$pick" == base/fonts ]]; then pick=fonts-and-icons; fi
  [[ "$pick" =~ ^[a-z][a-z0-9-]*$ && "$module" != all ]] || usage_error
fi
case "$module" in
  all) modules=(base dev boosters tools);;
  base|dev|boosters|tools) modules=("$module");;
  *) usage_error;;
esac

folder_of() {
  case "$1" in
    base) printf '%s\n' 01-base;;
    dev) printf '%s\n' 02-dev-essentials;;
    boosters) printf '%s\n' 03-boosters;;
    tools) printf '%s\n' 04-tools;;
  esac
}
leaves=()
owners=()
for m in "${modules[@]}"; do
  folder=$(folder_of "$m")
  found=0
  for d in "$root/$folder"/[0-9][0-9]-*/; do
    [[ -d "$d" && -r "$d/README.md" ]] || continue
    leaf=${d%/}; slug=${leaf##*/}; slug=${slug#??-}
    if [[ -n "$pick" && "$slug" != "$pick" ]]; then continue; fi
    if [[ "$connect" -eq 0 && -z "$pick" && -f "$d/Brewfile.optional" ]]; then continue; fi
    leaves+=("$leaf"); owners+=("$m"); found=1
  done
  [[ "$found" -eq 1 ]] || fail "No such item: $selector; see $folder/README.md"
done

sources=()
names=()
stage_config() {
  local f=$1 n=${1##*/} i
  for ((i=0;i<${#sources[@]};i++)); do
    if [[ "${names[$i]}" == "$n" ]]; then
      [[ "${sources[$i]}" == "$f" ]] || fail "Duplicate config filename: $n"
      return 0
    fi
  done
  sources+=("$f"); names+=("$n")
}
for d in "${leaves[@]}"; do
  for f in "$d"/config/*; do
    [[ -f "$f" ]] || continue
    [[ ! -L "$f" ]] || fail "Refusing a symlink template: $f"
    case "${f##*/}" in
      [0-9][0-9][0-9][0-9]-*.zsh|starship.toml|ghostty.config|nonavar-khat-editor) ;;
      *) fail "Unexpected config template: $f";;
    esac
    stage_config "$f"
  done
done
if (("${#sources[@]}")); then stage_config "$root/scripts/load.zsh"; fi

if [[ "$action" == plan ]]; then
  printf 'NoNavar plan: %s\n' "$selector"
  for m in "${modules[@]}"; do
    printf '\n[%s]\n' "$(folder_of "$m")"
    for ((i=0;i<${#leaves[@]};i++)); do
      [[ "${owners[$i]}" == "$m" ]] || continue
      d=${leaves[$i]}
      printf '  %s\n' "${d#"$root"/}"
      case "${d#"$root"/}" in
        01-base/01-homebrew) printf '    Homebrew prerequisite and official installer: 01-base/01-homebrew/README.md\n' ;;
        04-tools/01-khat) printf '    Uses an existing Khat or the pinned release during start: 04-tools/01-khat/README.md\n' ;;
      esac
      for f in "$d"/Brewfile "$d"/Brewfile.optional; do
        [[ ! -f "$f" ]] || sed 's/^/    /' "$f"
      done
    done
    if [[ "$m" == dev && -z "$pick" ]]; then
      printf '  Docker Desktop is included by start; inspect with ./02-dev-essentials/install plan docker\n'
    fi
  done
  if (("${#names[@]}")); then
    printf '\nConfig destination: %s\n' "$target"
    printf '  %s\n' "${names[@]}"
  fi
  exit 0
fi

[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || fail 'Installation supports Apple Silicon macOS. plan works anywhere.'

check_config() {
  local i path
  [[ ! -L "$target" ]] || fail "Config directory is a symlink: $target"
  for ((i=0;i<${#sources[@]};i++)); do
    path="$target/${names[$i]}"
    [[ ! -L "$path" ]] || fail "Refusing to overwrite symlink: $path"
    if [[ -e "$path" && ! -f "$path" ]]; then fail "Expected a normal file: $path"; fi
    if [[ "$connect" -eq 0 && -e "$path" ]] && ! cmp -s "${sources[$i]}" "$path"; then
      fail "Config already differs; keep it or merge the new template yourself: $path"
    fi
  done
}
if [[ "$action" == apply || "$action" == setup ]] && (("${#sources[@]}")); then check_config; fi

if [[ "$connect" -eq 1 ]] && (("${#sources[@]}")); then
  # The helper only plans changes here; publish config links after setup succeeds.
  source "$root/scripts/activate.sh"
  prepare_links
fi

write_managed() {
  local source=$1 path=$2 backup temp
  [[ ! -L "$path" ]] || fail "Refusing to overwrite symlink: $path"
  if [[ ! -e "$path" ]]; then
    (umask 022; set -o noclobber; /bin/cat "$source" > "$path")
  elif [[ "$connect" -eq 1 ]] && ! cmp -s "$source" "$path"; then
    [[ -f "$path" ]] || fail "Expected a normal file: $path"
    backup=$(mktemp "$path.nonavar-backup.XXXXXXXX")
    /bin/cat "$path" > "$backup"
    temp=$(mktemp "$path.nonavar-update.XXXXXXXX")
    if ! /bin/cat "$source" > "$temp" || ! mv -f "$temp" "$path"; then
      rm -f -- "$temp"
      fail "Could not update $path. Backup: $backup"
    fi
    printf 'Updated %s (backup: %s)\n' "$path" "$backup"
  fi
  if [[ "${path##*/}" == nonavar-khat-editor && ! -x "$path" ]]; then
    chmod u+x "$path"
  fi
}
needs_brew=0
if [[ "$action" == install || "$action" == setup ]]; then
  for d in "${leaves[@]}"; do
    if [[ -f "$d/Brewfile" || -f "$d/Brewfile.optional" || "${d##*/}" == 01-homebrew ]]; then
      needs_brew=1
    fi
  done
fi
stage=
if [[ "$needs_brew" -eq 1 ]]; then
  if command -v brew >/dev/null 2>&1; then brew_bin=$(command -v brew)
  elif [[ -x /opt/homebrew/bin/brew ]]; then brew_bin=/opt/homebrew/bin/brew
  else fail 'Install Homebrew first: https://brew.sh/ (see 01-base/01-homebrew/README.md).'; fi
  stage=$(mktemp -d)
  trap 'rm -rf -- "$stage"' EXIT
fi

pending=0
for m in "${modules[@]}"; do
  printf '\n[%s]\n' "$(folder_of "$m")"
  if [[ "$action" == install || "$action" == setup ]]; then
    if [[ -n "$stage" ]]; then
      manifest="$stage/$m.Brewfile"
      : > "$manifest"
      for ((i=0;i<${#leaves[@]};i++)); do
        [[ "${owners[$i]}" == "$m" ]] || continue
        d=${leaves[$i]}
        if [[ "$m" == base ]]; then
          # Each numbered base step finishes before the next one starts.
          manifest="$stage/$m-${d##*/}.Brewfile"
          : > "$manifest"
        fi
        for f in "$d"/Brewfile "$d"/Brewfile.optional; do
          if [[ -f "$f" ]]; then /bin/cat "$f" >>"$manifest"; printf '\n' >>"$manifest"; fi
        done
        if [[ "$m" == base && -s "$manifest" ]]; then
          "$brew_bin" bundle install --no-upgrade --file="$manifest"
        elif [[ "$m/$pick" == base/homebrew ]]; then
          "$brew_bin" --version
        fi
      done
      if [[ "$m" != base && -s "$manifest" ]]; then
        "$brew_bin" bundle install --no-upgrade --file="$manifest"
      fi
    fi
    for ((i=0;i<${#leaves[@]};i++)); do
      [[ "${owners[$i]}" == "$m" ]] || continue
      d=${leaves[$i]}
      if [[ "$connect" -eq 1 && -f "$d/install-release.sh" ]]; then
        release_status=0
        /bin/bash "$d/install-release.sh" || release_status=$?
        case "$release_status" in
          0) ;;
          4) pending=1 ;;
          *) fail "Could not install $(basename "$d"); see $d/README.md" ;;
        esac
      elif [[ -f "$d/check.sh" ]] && ! "$d/check.sh"; then pending=1
      fi
    done
  fi
  if [[ "$action" == apply || "$action" == setup ]]; then
    count=0
    for ((j=0;j<${#sources[@]};j++)); do
      f=${sources[$j]}
      [[ "$f" == "$root/$(folder_of "$m")/"* ]] || continue
      mkdir -p -- "$target"
      path="$target/${names[$j]}"
      write_managed "$f" "$path"
      count=$((count+1))
    done
    if [[ "$count" -eq 0 ]]; then printf 'No managed config for this selection.\n'; fi
  fi
done
if [[ "$action" == apply || "$action" == setup ]] && (("${#sources[@]}")); then
  mkdir -p -- "$target"
  loader="$target/load.zsh"
  write_managed "$root/scripts/load.zsh" "$loader"
  if [[ "$connect" -eq 1 ]]; then
    activate_links
    printf '\nOpen a new terminal tab; quit and reopen Ghostty if it was running.\n'
  else
    printf '\nConfig staged in %s. Your shell and Ghostty settings have not changed.\n' "$target"
    printf 'Run the same selection with start to connect these files.\n'
  fi
fi
if [[ "$pending" -eq 1 ]]; then
  printf '\nSome tools require separate setup; see 04-tools/README.md.\n' >&2
  exit 3
fi

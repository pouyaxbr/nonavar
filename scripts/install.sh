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
On macOS, start includes Docker Desktop; other actions only include an explicit dev/docker selection.
On Debian 13 (x86_64), NoNavar uses the Debian Ghostty package and Docker Engine + Compose, not Docker Desktop.
Installing Debian system packages may require sudo.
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
[[ "$action" == plan || -n "$platform" ]] || fail 'Installation supports Apple Silicon macOS and Debian 13 (x86_64). plan works anywhere.'
apt_updated=0
as_root=()
linux_system_leaf() {
  [[ "$platform" == linux-x86_64 ]] || return 1
  case "${1##*/}" in 05-ghostty|07-docker) return 0 ;; *) return 1 ;; esac
}
linux_apt_ready() {
  [[ -x /usr/bin/apt-get ]] || { printf 'Debian apt-get is required.\n' >&2; return 1; }
  if [[ "$EUID" -ne 0 ]]; then
    [[ -x /usr/bin/sudo && -t 0 ]] || {
      printf 'Installing Debian desktop or Docker packages needs sudo in an interactive terminal.\n' >&2
      return 1
    }
    printf 'Debian may ask for your administrator password for these system packages.\n'
    /usr/bin/sudo -v || return 1
    as_root=(/usr/bin/sudo -n)
  fi
  if [[ "$apt_updated" -eq 0 ]]; then
    "${as_root[@]}" /usr/bin/apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 -o APT::Update::Error-Mode=any update || return 1
    apt_updated=1
  fi
}
linux_apt_install() {
  "${as_root[@]}" /usr/bin/apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 -y --no-remove install "$@"
}
linux_prepare_fonts() {
  local required=()
  command -v unzip >/dev/null 2>&1 || required+=(unzip)
  command -v fc-cache >/dev/null 2>&1 || required+=(fontconfig)
  (("${#required[@]}" != 0)) || return 0
  linux_apt_ready && linux_apt_install --no-install-recommends "${required[@]}"
}
linux_install_ghostty() (
  local tmp pkg status
  status=$(/usr/bin/dpkg-query -W -f='${db:Status-Status}' ghostty 2>/dev/null || :)
  case "$status" in
    unpacked|half-*|triggers-*) printf 'An existing Debian Ghostty package needs attention; leaving it untouched.\n' >&2; exit 1 ;;
  esac
  if command -v ghostty >/dev/null 2>&1; then
    ghostty +version >/dev/null || { printf 'Existing Ghostty did not start; leaving it untouched.\n' >&2; exit 1; }
    printf 'Ghostty is already installed.\n'
    exit 0
  fi
  tmp=$(mktemp -d) || exit 1
  trap 'rm -rf -- "$tmp"' EXIT
  chmod 755 "$tmp" || exit 1
  pkg="$tmp/ghostty_1.4.0-0.ppa2_amd64_trixie.deb"
  /usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --retry 2 --connect-timeout 15 --max-time 120 \
    -o "$pkg" 'https://github.com/mkasberg/ghostty-ubuntu/releases/download/1.4.0-0-ppa2/ghostty_1.4.0-0.ppa2_amd64_trixie.deb' || exit 1
  printf '%s  %s\n' '82cae2f554a6a666ac9a79095f32d1e9f100a000aa4ba5d45cfea22e1e16c2b6' "$pkg" | /usr/bin/sha256sum --check --status || {
    printf 'Ghostty package checksum mismatch.\n' >&2; exit 1
  }
  [[ "$(/usr/bin/dpkg-deb -f "$pkg" Package)" == ghostty &&
     "$(/usr/bin/dpkg-deb -f "$pkg" Architecture)" == amd64 &&
     "$(/usr/bin/dpkg-deb -f "$pkg" Version)" == '1.4.0-0~ppa2' ]] || {
    printf 'Unexpected Ghostty package metadata.\n' >&2; exit 1
  }
  chmod 644 "$pkg" || exit 1
  linux_apt_ready &&
    linux_apt_install --no-install-recommends "$pkg" &&
    /usr/bin/ghostty +version >/dev/null
)
linux_install_docker() {
  local package
  if command -v dockerd >/dev/null 2>&1 && command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
    printf 'Existing Docker Engine and Compose retained.\n'
    return 0
  fi
  for package in docker-ce docker-ce-cli containerd.io podman-docker; do
    if /usr/bin/dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null | grep -Eq '^(installed|unpacked|half-|triggers-)'; then
      printf 'Existing %s was detected; refusing to replace its Docker provider.\n' "$package" >&2
      return 1
    fi
  done
  linux_apt_ready &&
    linux_apt_install docker.io docker-cli docker-compose kmod &&
    command -v dockerd >/dev/null &&
    docker --version &&
    docker compose version || return 1
  printf 'Docker Engine and Compose installed. No user was added to the Docker group by NoNavar.\n'
}
ghostty_failed=0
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
      if [[ "$platform" == linux-x86_64 && "${d##*/}" == 03-zsh ]]; then printf '    brew "zsh"\n'; fi
      if linux_system_leaf "$d"; then
        case "${d##*/}" in
          05-ghostty) printf '    apt: checksum-verified Ghostty 1.4.0 Debian amd64 package\n' ;;
          07-docker) printf '    apt: docker.io docker-cli docker-compose kmod (Engine and Compose)\n' ;;
        esac
        continue
      fi
      for f in "$d"/Brewfile "$d"/Brewfile.optional; do
        [[ ! -f "$f" ]] || sed 's/^/    /' "$f"
      done
    done
    if [[ "$m" == dev && -z "$pick" ]]; then
      if [[ "$platform" == linux-x86_64 ]]; then
        printf '  Docker Engine + Compose is included by start; inspect with ./02-dev-essentials/install plan docker\n'
      else
        printf '  Docker Desktop is included by start; inspect with ./02-dev-essentials/install plan docker\n'
      fi
    fi
  done
  if (("${#names[@]}")); then
    printf '\nConfig destination: %s\n' "$target"
    printf '  %s\n' "${names[@]}"
  fi
  exit 0
fi

template_contents() {
  if [[ "$platform" == linux-x86_64 && "${1##*/}" == ghostty.config ]]; then
    LC_ALL=C grep -E '^(theme|background-opacity|window-padding-x|window-padding-y|window-padding-balance|unfocused-split-opacity|font-family|font-size|adjust-cell-height|cursor-style|copy-on-select|mouse-hide-while-typing)[[:space:]]*=' "$1"
  else
    /bin/cat "$1"
  fi
}
check_config() {
  local i path
  [[ ! -L "$target" ]] || fail "Config directory is a symlink: $target"
  for ((i=0;i<${#sources[@]};i++)); do
    path="$target/${names[$i]}"
    [[ ! -L "$path" ]] || fail "Refusing to overwrite symlink: $path"
    if [[ -e "$path" && ! -f "$path" ]]; then fail "Expected a normal file: $path"; fi
    if [[ "$connect" -eq 0 && -e "$path" ]] && ! template_contents "${sources[$i]}" | cmp -s - "$path"; then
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
    (umask 022; set -o noclobber; template_contents "$source" > "$path")
  elif [[ "$connect" -eq 1 ]] && ! template_contents "$source" | cmp -s - "$path"; then
    [[ -f "$path" ]] || fail "Expected a normal file: $path"
    backup=$(mktemp "$path.nonavar-backup.XXXXXXXX")
    /bin/cat "$path" > "$backup"
    temp=$(mktemp "$path.nonavar-update.XXXXXXXX")
    if ! template_contents "$source" > "$temp" || ! mv -f "$temp" "$path"; then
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
    linux_system_leaf "$d" && continue
    if [[ -f "$d/Brewfile" || -f "$d/Brewfile.optional" || "${d##*/}" == 01-homebrew ]]; then
      needs_brew=1
    fi
  done
fi
stage=
if [[ "$needs_brew" -eq 1 ]]; then
  if command -v brew >/dev/null 2>&1; then brew_bin=$(command -v brew)
  elif [[ -x "$brew_default" ]]; then brew_bin=$brew_default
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
        linux_system_leaf "$d" && continue
        if [[ "$m" == base ]]; then
          # Each numbered base step finishes before the next one starts.
          manifest="$stage/$m-${d##*/}.Brewfile"
          : > "$manifest"
          if [[ "$platform" == linux-x86_64 && "${d##*/}" == 03-zsh ]]; then printf 'brew "zsh"\n' >>"$manifest"; fi
        fi
        for f in "$d"/Brewfile "$d"/Brewfile.optional; do
          if [[ -f "$f" ]]; then /bin/cat "$f" >>"$manifest"; printf '\n' >>"$manifest"; fi
        done
        if [[ "$m" == base && -s "$manifest" ]]; then
          if [[ "$platform" == linux-x86_64 && "${d##*/}" == 02-fonts-and-icons ]]; then
            if ! linux_prepare_fonts || ! "$brew_bin" bundle install --no-upgrade --file="$manifest" || ! fc-cache -f; then
              printf 'NoNavar: the font step needs attention; continuing.\n' >&2
              pending=1
            fi
          else
            "$brew_bin" bundle install --no-upgrade --file="$manifest"
          fi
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
      if linux_system_leaf "$d"; then
        case "${d##*/}" in
          05-ghostty) if ! linux_install_ghostty; then ghostty_failed=1; pending=1; printf 'NoNavar: Ghostty needs attention; continuing.\n' >&2; fi ;;
          07-docker) if ! linux_install_docker; then pending=1; printf 'NoNavar: Docker needs attention; continuing.\n' >&2; fi ;;
        esac
      elif [[ "$connect" -eq 1 && -f "$d/install-release.sh" ]]; then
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
      [[ "$ghostty_failed" == 0 || "${names[$j]}" != ghostty.config ]] || continue
      mkdir -p -- "$target"
      path="$target/${names[$j]}"
      write_managed "$f" "$path"
      if [[ "$platform" == linux-x86_64 && "${names[$j]}" == ghostty.config && "$connect" -eq 1 ]]; then
        if ! ghostty +validate-config --config-file="$path"; then
          printf 'NoNavar: Ghostty config did not pass validation; it was not connected.\n' >&2
          ghostty_failed=1
          pending=1
        fi
      fi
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
    if [[ "$platform" == darwin-arm64 ]]; then
      printf '\nOpen a new terminal tab; quit and reopen Ghostty if it was running.\n'
    else
      printf '\nStart Zsh to load NoNavar.\n'
    fi
  else
    printf '\nConfig staged in %s. Your shell and Ghostty settings have not changed.\n' "$target"
    printf 'Run the same selection with start to connect these files.\n'
  fi
fi
if [[ "$pending" -eq 1 ]]; then
  if [[ "$platform" == linux-x86_64 ]]; then
    printf '\nSome items need attention; review the reported steps above.\n' >&2
  else
    printf '\nSome tools require separate setup; see 04-tools/README.md.\n' >&2
  fi
  exit 3
fi

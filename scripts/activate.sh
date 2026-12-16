# Sourced by install.sh for the explicit start action only.
link_paths=()
link_lines=()
queue_link() {
  local file=$1 line=$2 old=${3:-} parent=${1%/*}
  [[ "$file" == /* && "$file" != *$'\n'* ]] || fail "Unsupported startup file path: $file"
  [[ ! -L "$file" && ! -L "$parent" ]] || fail "Startup path is a symlink; no automatic edits: $file"
  if [[ -e "$file" ]]; then
    [[ -f "$file" && -r "$file" && -w "$file" ]] || fail "Startup file is not writable: $file"
    if grep -Fqx -e "$line" -e "$old" "$file"; then printf 'Already connected: %s\n' "$file"; return; fi
  fi
  link_paths+=("$file"); link_lines+=("$line")
  printf 'Will connect: %s (existing file is backed up first)\n' "$file"
}
prepare_links() {
  local name ghost=0 z=0 file candidate xdg=${XDG_CONFIG_HOME:-$HOME/.config} mac escaped
  mac="$HOME/Library/Application Support/com.mitchellh.ghostty"
  [[ "$target" == /* && "$target" != *$'\n'* && "$target" != *$'\r'* && "$target" != *\"* && "$target" != *\\* ]] || fail "Unsupported config directory: $target"
  for name in "${names[@]}"; do
    case "$name" in
      ghostty.config) ghost=1 ;;
      [0-9][0-9][0-9][0-9]-*.zsh) z=1 ;;
    esac
  done
  if [[ "$ghost" -eq 1 ]]; then
    if [[ "${platform:-}" == linux-x86_64 ]]; then
      file="$xdg/ghostty/config.ghostty"
    else
      file="$mac/config.ghostty"
      for candidate in "$mac/config" "$mac/config.ghostty" "$xdg/ghostty/config" "$xdg/ghostty/config.ghostty"; do
        if [[ -e "$candidate" || -L "$candidate" ]]; then file=$candidate; break; fi
      done
    fi
    queue_link "$file" "config-file = $target/ghostty.config" "config-file = \"$target/ghostty.config\""
  fi
  if [[ "$z" -eq 1 ]]; then
    printf -v escaped %q "$target/load.zsh"
    queue_link "${ZDOTDIR:-$HOME}/.zshrc" "source $escaped" 'source "${XDG_CONFIG_HOME:-$HOME/.config}/nonavar/load.zsh"'
  fi
}
activate_links() {
  local i file line backup
  for ((i=0;i<${#link_paths[@]};i++)); do
    file=${link_paths[$i]}; line=${link_lines[$i]}
    if [[ "${ghostty_failed:-0}" == 1 && "$line" == "config-file = $target/ghostty.config" ]]; then continue; fi
    [[ ! -L "$file" && ! -L "${file%/*}" ]] || fail "Startup path became a symlink: $file"
    mkdir -p -- "${file%/*}"
    if [[ -e "$file" ]]; then
      grep -Fqx "$line" "$file" && continue
      backup=$(mktemp "$file.nonavar-backup.XXXXXXXX")
      /bin/cat "$file" > "$backup"
      printf 'Backup: %s\n' "$backup"
      printf '\n# NoNavar\n%s\n' "$line" >> "$file"
    else
      (umask 077; set -o noclobber; printf '# NoNavar\n%s\n' "$line" > "$file")
    fi
    printf 'Connected: %s\n' "$file"
  done
}

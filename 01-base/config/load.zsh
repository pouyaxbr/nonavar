# Opt-in loader for interactive Zsh sessions only.
[[ -o interactive ]] || return 0
[[ -z ${NONAVAR_LOADED:-} ]] || return 0
typeset -g NONAVAR_LOADED=1

# Give binaries installed by Homebrew a predictable path from Ghostty.
if ! command -v brew >/dev/null 2>&1 && [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
fi

# Load at shell scope; several plugins define persistent Zsh variables.
_nonavar_root=${${(%):-%N}:A:h}
_nonavar_prefix=${HOMEBREW_PREFIX:-/opt/homebrew}
for _nonavar_module in base dev boosters; do
  [[ -r "$_nonavar_root/$_nonavar_module.zsh" ]] && source "$_nonavar_root/$_nonavar_module.zsh"
done
# The highlighter must be sourced after other ZLE widgets.
if [[ -r "$_nonavar_root/base.zsh" && -r "$_nonavar_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh" ]]; then
  source "$_nonavar_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
fi
unset _nonavar_root _nonavar_prefix _nonavar_module

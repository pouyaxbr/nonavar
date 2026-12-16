# Opt-in, interactive-only loader. Each tool's fragment is independent.
[[ -o interactive ]] || return 0
[[ -z ${NONAVAR_LOADED:-} ]] || return 0
typeset -g NONAVAR_LOADED=1

_nonavar_default_prefix=/opt/homebrew
[[ "$OSTYPE" != linux* ]] || _nonavar_default_prefix=/home/linuxbrew/.linuxbrew
if ! command -v brew >/dev/null 2>&1 && [[ -x "$_nonavar_default_prefix/bin/brew" ]]; then
  eval "$("$_nonavar_default_prefix/bin/brew" shellenv)"
fi

# Load at shell scope; several plugins define persistent Zsh variables.
_nonavar_root=${${(%):-%N}:A:h}
_nonavar_prefix=${HOMEBREW_PREFIX:-$_nonavar_default_prefix}
for _nonavar_fragment in "$_nonavar_root"/[0-9][0-9][0-9][0-9]-*.zsh(N); do
  source "$_nonavar_fragment"
done
unset _nonavar_root _nonavar_prefix _nonavar_fragment _nonavar_default_prefix

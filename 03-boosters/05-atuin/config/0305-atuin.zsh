[[ -o interactive ]] || return 0
if (( ! $+functions[_atuin_search] && ! $+functions[__atuin_search_cmd] )) && command -v atuin >/dev/null 2>&1; then
  eval "$(atuin init zsh --disable-up-arrow)"
fi

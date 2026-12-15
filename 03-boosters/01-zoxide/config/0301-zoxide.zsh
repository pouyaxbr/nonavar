[[ -o interactive ]] || return 0
if (( ! $+functions[__zoxide_hook] && ! $+functions[z] && ! $+aliases[z] )) && command -v zoxide >/dev/null 2>&1; then
  eval "$(zoxide init zsh)"
fi

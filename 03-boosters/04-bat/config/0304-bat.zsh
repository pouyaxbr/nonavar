[[ -o interactive ]] || return 0
if (( ! $+aliases[cat] && ! $+functions[cat] )) && command -v bat >/dev/null 2>&1; then
  alias cat='bat'
fi

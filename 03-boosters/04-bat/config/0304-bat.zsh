[[ -o interactive ]] || return 0
command -v bat >/dev/null 2>&1 && alias cat='bat'

[[ -o interactive ]] || return 0
if command -v eza >/dev/null 2>&1; then
  (( $+aliases[ls] || $+functions[ls] )) || alias ls='eza --icons --group-directories-first'
  (( $+aliases[ll] || $+functions[ll] )) || alias ll='eza -la --icons --git --group-directories-first'
fi

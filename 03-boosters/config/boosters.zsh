# Interactive only; these aliases never change scripts or CI.
if command -v eza >/dev/null 2>&1; then
  alias ls='eza --icons --group-directories-first'
  alias ll='eza -la --icons --git --group-directories-first'
fi
command -v bat >/dev/null 2>&1 && alias cat='bat'
if command -v zoxide >/dev/null 2>&1; then
  eval "$(zoxide init zsh)"
fi
if command -v atuin >/dev/null 2>&1; then
  # No account, login, history import or sync command is run here.
  eval "$(atuin init zsh --disable-up-arrow)"
fi

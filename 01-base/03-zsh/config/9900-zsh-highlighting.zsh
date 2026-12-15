# Syntax highlighting comes after the other ZLE widgets.
if (( ! $+functions[_zsh_highlight] )) && [[ -r "$_nonavar_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh" ]]; then
  source "$_nonavar_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
fi

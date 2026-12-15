# Syntax highlighting comes after the other ZLE widgets.
if [[ -r "$_nonavar_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh" ]]; then
  source "$_nonavar_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
fi

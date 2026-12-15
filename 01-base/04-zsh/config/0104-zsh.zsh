if (( ! $+functions[compdef] )); then
  autoload -Uz compinit
  compinit -i -D
fi
if [[ -r "$_nonavar_prefix/share/zsh-autosuggestions/zsh-autosuggestions.zsh" ]]; then
  source "$_nonavar_prefix/share/zsh-autosuggestions/zsh-autosuggestions.zsh"
fi

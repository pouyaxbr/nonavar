# Loaded only via load.zsh; variables are provided by the loader.
if (( ! $+functions[compdef] )); then
  autoload -Uz compinit
  # Ignore insecure completion dirs and don't write a dump during bootstrap.
  compinit -i -D
fi
if [[ -r "$_nonavar_prefix/share/zsh-autosuggestions/zsh-autosuggestions.zsh" ]]; then
  source "$_nonavar_prefix/share/zsh-autosuggestions/zsh-autosuggestions.zsh"
fi
if command -v starship >/dev/null 2>&1; then
  export STARSHIP_CONFIG="$_nonavar_root/starship.toml"
  eval "$(starship init zsh)"
fi

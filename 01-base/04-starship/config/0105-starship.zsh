if (( ! $+functions[prompt_starship_precmd] )) && command -v starship >/dev/null 2>&1; then
  export STARSHIP_CONFIG="$_nonavar_root/starship.toml"
  eval "$(starship init zsh)"
fi

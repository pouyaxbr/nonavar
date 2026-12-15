typeset -gU path PATH
[[ ":$PATH:" == *":$HOME/.local/bin:"* ]] || path=("$HOME/.local/bin" "${path[@]}")
if [[ -x "$_nonavar_root/nonavar-khat-editor" ]] && command -v khat >/dev/null 2>&1; then
  path=("$_nonavar_root" "${path[@]}")
  export EDITOR=nonavar-khat-editor VISUAL=nonavar-khat-editor
fi

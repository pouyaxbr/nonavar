# Prefer the versioned Homebrew Python only in an opted-in Zsh session.
typeset -gU path PATH
[[ ! -d "$_nonavar_prefix/opt/python@3.14/libexec/bin" ]] || path=("$_nonavar_prefix/opt/python@3.14/libexec/bin" $path)

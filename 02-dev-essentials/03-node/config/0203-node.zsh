# Homebrew's versioned Node isn't always on the default PATH.
typeset -gU path PATH
[[ ! -d "$_nonavar_prefix/opt/node@24/bin" ]] || path=("$_nonavar_prefix/opt/node@24/bin" $path)

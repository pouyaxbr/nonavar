# Homebrew's versioned Node isn't always on the default PATH.
typeset -gU path PATH
if [[ -d "$_nonavar_prefix/opt/node@24/bin" && ":$PATH:" != *":$_nonavar_prefix/opt/node@24/bin:"* ]]; then
  path=("$_nonavar_prefix/opt/node@24/bin" $path)
fi

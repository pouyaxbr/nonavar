# Use our versioned runtime only after this module is explicitly enabled.
typeset -gU path PATH
[[ ! -d "$_nonavar_prefix/opt/node@24/bin" ]] || path=("$_nonavar_prefix/opt/node@24/bin" $path)
[[ ! -d "$_nonavar_prefix/opt/python@3.14/libexec/bin" ]] || path=("$_nonavar_prefix/opt/python@3.14/libexec/bin" $path)

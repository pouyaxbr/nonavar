#!/bin/sh
# Stage a local package; no network, publishing, changes to PATH, or install.
# Arguments: verified runtime directory, empty output directory.
set -eu
runtime=$(CDPATH='' cd -- "$1" && pwd -P)
out=$(CDPATH='' cd -- "$2" && pwd -P)
test -z "$(ls -A "$out")" || { echo "Output directory must be empty." >&2; exit 1; }
root=$out/khat
mkdir -p "$root/bin" "$root/libexec" "$root/editor" "$root/share" "$root/THIRD_PARTY" "$root/libexec/settings-shell"
install -m 755 "$runtime/khat" "$root/bin/khat"
install -m 755 "$runtime/bin/khat-nama" "$root/bin/khat-nama"
install -m 755 "$runtime/editor/khat-editor" "$root/editor/khat-editor"
install -m 755 "$runtime/editor/micro-rtl-bin" "$root/editor/micro-rtl-bin"
for file in khat_ui.py khat_document.py khat_local.py khat_reader.py khat_settings.py khat_gard_files.py khat-live.zsh; do
    install -m 644 "$runtime/$file" "$root/libexec/$file"
done
if [ "$(uname -s)" = Darwin ]; then
    install -m 755 "$runtime/libexec/khat-gard-trash" "$root/libexec/khat-gard-trash"
fi
install -m 644 "$runtime/settings-shell/.zshrc" "$root/libexec/settings-shell/.zshrc"
install -m 755 "$runtime/settings-shell/khat-editor" "$root/libexec/settings-shell/khat-editor"
install -m 644 "$runtime/share/logo.png" "$root/share/logo.png"
if [ -f "$runtime/share/logo-header.png" ]; then
    install -m 644 "$runtime/share/logo-header.png" "$root/share/logo-header.png"
fi
install -m 644 "$runtime/share/khat-git-pager.config" "$root/share/khat-git-pager.config"
for sub in renderer editor toolchains; do
    if [ -d "$runtime/THIRD_PARTY/$sub" ]; then
        mkdir "$root/THIRD_PARTY/$sub"
        cp -R "$runtime/THIRD_PARTY/$sub/." "$root/THIRD_PARTY/$sub/"
    fi
done
install -m 644 "$runtime/THIRD_PARTY/NOTICE.md" "$root/THIRD_PARTY/NOTICE.md"
if [ -f "$runtime/THIRD_PARTY/BUILD.md" ]; then
    install -m 644 "$runtime/THIRD_PARTY/BUILD.md" "$root/THIRD_PARTY/BUILD.md"
fi
# No mutable HOME state, previous installations, private source tree, or build caches.
if find "$root" \( -type l -o -type s -o -type p \) | grep -q .; then
    echo "Unexpected special files in package." >&2
    exit 1
fi
version=$("$root/bin/khat" --version | sed -n 's/^KHAT //p')
case "$version" in
    ""|*[!0-9.]*) exit 1 ;;
esac
case "$(uname -s):$(uname -m)" in
    Darwin:arm64) platform=macos-arm64 ;;
    Linux:x86_64) platform=linux-x86_64 ;;
    *) echo "Unsupported package build platform." >&2; exit 1 ;;
esac
archive=$out/khat-v$version-$platform.tar.gz
COPYFILE_DISABLE=1 /usr/bin/tar -czf "$archive" -C "$out" khat
shasum -a 256 "$archive"


# Build the native companions for Khat 2.0.0

For the portable source tree, follow the [renderer](../renderer/BUILD-renderer.md) and [editor](../editor/README.md) patch sequences. Use the architecture-specific notices in the archive when rebuilding a published binary. The renderer is built in compact form; it does not embed legacy TextMate assets. Khat's own artwork is credited separately to Pouya Bahrami; the third-party licenses apply to their respective components.

## Renderer
Check out [mddog 1.15.1](https://github.com/qu8n/mddog/tree/09d04b55628b857e7b4c6f6e43645816ce07b1b8) at commit `09d04b55628b857e7b4c6f6e43645816ce07b1b8`. Apply the Khat keys patch then the compact renderer patch from the archive's `THIRD_PARTY/renderer/` directory, in that order. Build with Rust 1.100.1, commit `20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`:

```sh
git apply "$NOTICES/renderer/mddog-1.0.1-keys.patch"
git apply "$NOTICES/renderer/release-compact-renderer.patch"
git apply "$NOTICES/renderer/nama-engine.patch"
git apply "$NOTICES/renderer/nama-view.patch"
git apply "$NOTICES/renderer/nama-rtl-highlight.patch"
cargo build --release --locked --target aarch64-apple-darwin --bin mdd
```

The native output replaces `bin/khat-nama` in your own extracted copy. The compiled macOS dependency and notice inventory is under `renderer/dependencies/`. Compact builds omit the legacy bundled TextMate assets; Markdown fences for unsupported languages (e.g. Bash, JSON, YAML) may display uncolored. Standalone HTML highlighting is unaffected.

## Editor: rebuild or use a modified LGPL dependency

Set `NOTICES` to an absolute path to the archive's `THIRD_PARTY` directory. Start from a clean [Micro 2.0.15 checkout](https://github.com/micro-editor/micro/tree/6a62575bcfdf4965f187eedafceb3400316e612b) at commit `6a62575bcfdf4965f187eedafceb3400316e612b`, and use the Go version recorded in the platform archive's build metadata. The archive includes the exact Micro and tcell patches and records the linked modules and checksums from the shipped executable. Standard Go module tooling resolves the rest against the patched source's `go.mod` and `go.sum`.

```sh
git apply "$NOTICES/editor/build-source/micro-v2.0.15.patch"
git apply "$NOTICES/editor/build-source/khan-start-selection.patch"
git apply "$NOTICES/editor/build-source/khat-negar-chrome.patch"
go mod download github.com/micro-editor/tcell/v2@v2.0.13
cp -R "$(go env GOMODCACHE)/github.com/micro-editor/tcell/v2@v2.0.13" ./khat-tcell
chmod -R u+w ./khat-tcell
git apply --directory=khat-tcell "$NOTICES/editor/build-source/tcell-v2.0.13.patch"
git apply "$NOTICES/editor/build-source/khat-negar-logo.patch"
CGO_ENABLED=0 GOOS=darwin GOARCH=arm64 go build -trimpath -o micro-rtl-bin ./cmd/micro
go version -m ./micro-rtl-bin
```

To link a modified textprocessing library, unpack the verified corresponding module archive into a disposable directory and copy its contents into the Micro checkout. Edit any code in that copy, then use an explicit Go replacement and rebuild:

```sh
tmp=$(mktemp -d)
unzip -q "$NOTICES/editor/corresponding-source/textprocessing-v0.0.6.zip" -d "$tmp"
cp -R "$tmp/github.com/benoitkugler/textprocessing@v0.0.6" ./relink-textprocessing
chmod -R u+w ./relink-textprocessing
# Make your changes under ./relink-textprocessing.
go mod edit -replace=github.com/benoitkugler/textprocessing=./relink-textprocessing
CGO_ENABLED=0 GOOS=darwin GOARCH=arm64 go build -trimpath -o micro-rtl-bin ./cmd/micro
go version -m ./micro-rtl-bin
```

In your own archive copy, replace `editor/micro-rtl-bin` with that build. The package launcher does not enforce a binary hash after installation. No repository write, private tool or special release signature is necessary to rebuild the editor. Our engineering test added a visible marker in the library, confirmed the replacement route in the isolated Darwin binary and ran an equivalent Linux probe to print the marker; that probe is not part of this archive and is not a Linux release.

The archived textprocessing and gopher-luar module source hashes are in `editor/corresponding-source/VERIFIED.json`; these match module hashes embedded in the shipped editor. The module-root and FriBidi subdirectory license texts are both included. These instructions document a working rebuild mechanism, not a legal opinion about distribution.


## Khat Gard trash

macOS builds use a native Foundation helper. Build the bundled source and put
the executable under `libexec/khat-gard-trash` in the clean runtime:

```sh
swiftc -O "$NOTICES/editor/build-source/khat-gard-trash.swift" -o libexec/khat-gard-trash
```

On Debian, Gard uses `gio trash` when available (provided by
`libglib2.0-bin`). If unavailable, Khat reports that safely instead of
permanently removing the file.

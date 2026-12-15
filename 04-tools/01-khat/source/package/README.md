# Assemble a local Khat package

The reviewed archive is for macOS on Apple Silicon only. Python 3.9+ is required for the terminal UI; rich graphics also require a compatible terminal. Neither Homebrew nor Rust/Go is needed to run prebuilt companions. The package uses its own editor adapter and home-scoped config. It does not import an existing Micro configuration, modify shell aliases, or choose the user's editor.

Prepare a verified runtime with `khat`, the three Python modules alongside it, an executable `bin/khat-nama`, `editor/khat-editor`, an executable `editor/micro-rtl-bin`, and `share/logo.png`. Use the separate renderer/editor source notes to build the binaries or reproduce the recorded test versions. Assemble the license inventory under `THIRD_PARTY/{renderer,editor}` and the package notice at `THIRD_PARTY/NOTICE.md`. The available Rust dependency inventory can be generated with Python 3.11+ using `collect-rust-notices.py CARGO_TARGET_DIR/release OUT_DIR`; this scans build dependency records, may list build-only dependencies, and reports crates whose license files must be obtained elsewhere.

Create an empty output directory and run `stage-package.sh VERIFIED_RUNTIME_DIR EMPTY_OUTPUT_DIR`. The script emits a checksum and stages the archive root `khat/`. Before distribution, verify the asset's checksum, notice/source completeness (including third-party embedded assets), install under an empty HOME, and record only the exact published tag, basename and checksum in `release.tsv`. Loading the source snapshot does not constitute a release.


# Build the Khat reader

On Apple Silicon, use Rust/Cargo and the platform build dependencies for [mddog 1.15.1 at `09d04b55628b857e7b4c6f6e43645816ce07b1b8`](https://github.com/qu8n/mddog/tree/09d04b55628b857e7b4c6f6e43645816ce07b1b8). From that checkout:

```sh
git apply /path/to/mddog-1.0.1.patch
git apply /path/to/khat-nama-chrome.patch
git apply /path/to/renderer-header-logo.patch
cargo build --release --locked --bin mdd
```

Stage `target/release/mdd` as `bin/khat-nama` beside the launcher. This build was tested with locked dependencies on Apple Silicon. Keep the upstream MIT license in this directory and the dependencies’ notices, including corresponding source access for the MPL-2.0-covered `nucleo-matcher`. See [editor build instructions](../editor/README.md) and [package verification](../package/README.md).

The UI requires Python 3.9+ in a POSIX terminal. Compatible terminals can display bounded static SVG previews without a runtime converter; active elements and external resources are omitted. Otherwise Khat shows text or metadata; `e` opens SVG source if the editor is available. HTML stays syntax-highlighted source. Set `KHAT_MDD` to override the reader path.

Shortcut fallbacks default to Apple's Persian layout. Set `KHAT_PERSIAN_LAYOUT=isiri` or `KHAT_PERSIAN_LAYOUT=qwerty` for macOS Persian–ISIRI2901 or Persian–QWERTY when the terminal does not report its base-layout key. Arrow keys, Enter, Escape, and Control shortcuts remain available.

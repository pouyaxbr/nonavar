# KHAT 1.0.1 renderer build notes

From an environment with Rust/Cargo and the platform build dependencies for mddog, use the public mddog checkout at commit 09d04b55628b857e7b4c6f6e43645816ce07b1b8:
https://github.com/qu8n/mddog/tree/09d04b55628b857e7b4c6f6e43645816ce07b1b8

Apply the local source patch using `git apply /path/to/mddog-1.0.1.patch`, then build with `cargo build --release --locked --bin mdd`. The stage's executable name is `bin/khat-nama`. This was built with the locked dependencies on Apple Silicon; the separate editor build is documented with its own source. The upstream MIT license in this folder applies to mddog. Other dependencies retain their respective licenses and notices, including the MPL-2.0-covered nucleo-matcher; distribute the required notices and relevant source access when packaging a binary. This repository source snapshot is not a downloadable release.

The launcher/UI need Python 3.9+ in a POSIX terminal. For static SVG, install the locally built viewer companion at `bin/khat-nama` alongside the launcher; no SVG converter needs to be downloaded at runtime. Unsupported graphics terminals use text/metadata and can still open SVG source using `e` when the editor companion is present. SVG thumbnails are bounded and omit active elements or external resources. HTML is shown as syntax-colored source, not a rendered web page. The viewer path is configurable with `KHAT_MDD`; the editor runtime uses its existing scoped launcher and the configured editor companion.

By default, the letter-shortcut fallbacks correspond to Apple's Persian layout. Use `KHAT_PERSIAN_LAYOUT=isiri` or `KHAT_PERSIAN_LAYOUT=qwerty` for macOS Persian–ISIRI2901 or Persian–QWERTY when the terminal does not report its base-layout key. Arrow keys, Enter, Esc, and Control shortcuts remain available.


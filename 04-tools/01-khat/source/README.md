# Khat 1.0.1 source

Khat 1.0.1 targets Apple Silicon Macs. This directory contains the launcher, Python terminal UI, source patches, and tests. It is not a standalone installer.

- [Build the reader](renderer/BUILD-renderer.md) and [build the editor](editor/README.md).
- [Assemble and verify a package](package/README.md); see its [third-party notice](package/NOTICE.md).
- `tests/` contains regression tests for previews and the rich reader.

On compatible terminals, Khat renders static SVG with the reader companion. Otherwise, it offers a fallback and can open the file with the system. HTML opens as syntax-highlighted source. Persian shortcuts were checked with Apple’s Persian layout and simulated terminal key input.

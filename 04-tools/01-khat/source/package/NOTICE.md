# Khat 1.0.1 package verification notice

This is a local verification build, not a published release. The wrapper and Python sources use package-relative paths. The two compiled companions are currently for Apple Silicon; they link system frameworks only. A compatible Python 3.9+ is required for the landing and file browser. A Nerd Font is optional and is not included.

- Renderer upstream: [mddog 1.15.1 at exact commit](https://github.com/qu8n/mddog/tree/09d04b55628b857e7b4c6f6e43645816ce07b1b8), with Khat source modifications documented in the NoNavar repository. The build contains compiled Rust third-party crates and embedded upstream assets.
- Editor upstream: [Micro 2.0.15 at exact commit](https://github.com/micro-editor/micro/tree/6a62575bcfdf4965f187eedafceb3400316e612b), with Khat source modifications and [tcell 2.0.13](https://github.com/micro-editor/tcell/tree/v2.0.13).
- The renderer subfolder records the compiled Rust dependency inventory and available notices, including corresponding source for the MPL-2.0 dependency where locally available. The editor subfolder records the checked Go dependency notices.
- A public release still requires reconciling any outstanding notice gaps for embedded TextMate themes/grammars, checking the user-owned logo's distribution rights, and validating the release asset and checksum through the published installer. This local build is not permission or evidence for public distribution.


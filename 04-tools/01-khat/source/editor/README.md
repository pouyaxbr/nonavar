# Build the Khat editor

The Khat editor patches [Micro v2.0.15](https://github.com/micro-editor/micro/tree/v2.0.15) at commit `6a62575bcfdf4965f187eedafceb3400316e612b` and `github.com/micro-editor/tcell/v2@v2.0.13`. Retain both upstream licenses in any distribution. The build does not modify user shell or terminal settings.

From a clean Micro checkout with Go dependencies available:

```sh
git apply /path/to/micro-v2.0.15.patch
git apply /path/to/khan-start-selection.patch
git apply /path/to/khat-negar-chrome.patch
go mod download github.com/micro-editor/tcell/v2@v2.0.13
cp -R "$(go env GOMODCACHE)/github.com/micro-editor/tcell/v2@v2.0.13" ./khat-tcell
chmod -R u+w ./khat-tcell
git apply --directory=khat-tcell /path/to/tcell-v2.0.13.patch
git apply /path/to/khat-negar-logo.patch
go test ./internal/display ./internal/action ./internal/buffer
go test github.com/micro-editor/tcell/v2 -run '^TestKhat'
CGO_ENABLED=0 go build -trimpath -o micro-rtl-bin ./cmd/micro
```

The launcher sets `KHAT_EDITOR_PREVIEW` to its own path for switching between the editor and the reader.

## Optional Command bindings in Ghostty

Ghostty reserves some Command-arrow shortcuts for prompt navigation. Without changing Ghostty, use Home/End for line boundaries, Ctrl+Home/End for document boundaries, and add Shift to select. Apply these overrides only in a dedicated Khat configuration or invocation: changing global Ghostty bindings also affects the shell and other programs.

```ini
keybind = super+arrow_left=csi:1;9D
keybind = super+arrow_right=csi:1;9C
keybind = super+arrow_up=csi:1;9A
keybind = super+arrow_down=csi:1;9B
keybind = super+shift+arrow_left=csi:1;10D
keybind = super+shift+arrow_right=csi:1;10C
keybind = super+shift+arrow_up=csi:1;10A
keybind = super+shift+arrow_down=csi:1;10B
```

## Persian keyboard input

Editor shortcuts map equivalent letters only when the terminal reports Ctrl. Precedence is the physical key reported in CSI-u, Apple's ANSI Persian layout, then legacy terminal input. Ordinary `ژ`, `؟` and `/` must stay ordinary input. If Ctrl+/ arrives as an unmodified slash, use Ctrl+_ to toggle a comment.

# خط نگار: ساخت از سورس

این دو وصله برای نسخهٔ مشخصِ خط‌نگار هستند، نه یک تغییر در تنظیمات ترمینال یا پوستهٔ کاربر.

- پایهٔ ادیتور: [Micro v2.0.15](https://github.com/micro-editor/micro/tree/v2.0.15)، کامیت `6a62575bcfdf4965f187eedafceb3400316e612b`.
- پایهٔ کلیدخوان ترمینال: ماژول `github.com/micro-editor/tcell/v2@v2.0.13`.
- نسخه‌های Go و ماژول‌ها را جدا از فایل اجرایی و تنظیمات کاربر نگه دارید. مجوزهای Micro و tcell در ریشهٔ سورس‌های بالادست هستند و در توزیع باید بمانند.

در یک کپی تازه از سورس Micro، با دسترسی به وابستگی‌های Go:

```sh
git apply /path/to/micro-v2.0.15.patch
go mod download github.com/micro-editor/tcell/v2@v2.0.13
cp -R "$(go env GOMODCACHE)/github.com/micro-editor/tcell/v2@v2.0.13" ./khat-tcell
chmod -R u+w ./khat-tcell
git apply --directory=khat-tcell /path/to/tcell-v2.0.13.patch
go test ./internal/display ./internal/action ./internal/buffer
go test github.com/micro-editor/tcell/v2 -run '^TestKhatCSIu$'
CGO_ENABLED=0 go build -trimpath -o micro-rtl-bin ./cmd/micro
```

این فایل اجرایی فقط ادیتور است؛ برای رفت‌وبرگشت با خط‌نما، لانچر خط متغیر `KHAT_EDITOR_PREVIEW` را به مسیر خودش تنظیم می‌کند.

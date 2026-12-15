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
go test github.com/micro-editor/tcell/v2 -run '^TestKhat'
CGO_ENABLED=0 go build -trimpath -o micro-rtl-bin ./cmd/micro
```

این فایل اجرایی فقط ادیتور است؛ برای رفت‌وبرگشت با خط‌نما، لانچر خط متغیر `KHAT_EDITOR_PREVIEW` را به مسیر خودش تنظیم می‌کند.

## کلیدهای Command در Ghostty (اختیاری)

خود خط‌نگار دنباله‌های Command را می‌فهمد؛ Ghostty به‌صورت پیش‌فرض چندتا از آن‌ها را برای جابه‌جایی بین پرامپت‌ها نگه می‌دارد. `Home/End` برای لبهٔ خط و `Ctrl+Home/End` برای ابتدا/انتهای فایل (با Shift برای انتخاب) بدون تغییر Ghostty کار می‌کنند. این نمونه را **فقط در یک پروفایل/اجرای جدا که مخصوص خط است** فعال کنید؛ گذاشتنش در تنظیمات سراسری Ghostty، میان‌برهای قبلی پوسته و دیگر برنامه‌های ترمینالی را هم عوض می‌کند.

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

## کلیدهای فارسی و انگلیسی

کلیدهای ویرایش فقط وقتی به حروف معادل نگاشت می‌شوند که ترمینال واقعاً Ctrl را گزارش کند. ترتیب اولویت: کلید فیزیکی گزارش‌شده در CSI-u، چیدمان ANSI «Persian» اپل، سپس مسیر قدیمی ترمینال. نوشتن «ژ»، «؟» و «/» نباید میان‌بر اجرا کند. اگر ترمینال در جواب Ctrl+/ فقط یک «/» بی‌علامت می‌دهد، `Ctrl+_` میان‌بر جایگزین برای کامنت است.

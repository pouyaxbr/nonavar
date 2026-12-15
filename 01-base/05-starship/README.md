# ۰۵ - Starship

[پایه ترمینال](../README.md) | [بعدی: الزامات توسعه](../../02-dev-essentials/README.md)

Starship ظاهر خط فرمان رو می‌سازه. با [قالب نو نوار](config/starship.toml)، اول مسیر پوشه رو می‌بینی و اگر داخل ریپوی Git باشی، شاخه و تغییرات هم کنارش میاد.

![نوار Starship با مسیر فعلی و شاخه main](assets/starship-preview.webp)

## نصب تکی

```bash
./01-base/install plan starship
./01-base/install setup starship
```

اگه [لودر Zsh](../04-zsh/) رو فعال کردی، یه تب تازه باز کن. اگر نه، همین یک بار دستی اجراش کن:

```zsh
source "${XDG_CONFIG_HOME:-$HOME/.config}/nonavar/load.zsh"
```

تنظیم Starship موجودت بازنویسی نمی‌شه؛ لودر فقط در شل‌هایی که فعالش کردی به تنظیم جداگانه نو نوار اشاره می‌کنه. اگه Starship رو از جای دیگه راه انداختی، با دو روش هم‌زمان شروعش نکن.

### امتحانش کن

`starship --version` رو بزن و داخل یه ریپوی Git برو. شاخه باید کنار مسیر بیاد و در صورت وجود تغییر، وضعیت هم ظاهر می‌شه. برای آیکن درست [فونت Maple Mono NF](../03-maple-mono/) لازمه.

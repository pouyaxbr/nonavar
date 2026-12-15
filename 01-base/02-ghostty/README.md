# ۰۲ - Ghostty

[پایه ترمینال](../README.md) | [بعدی: Maple Mono NF](../03-maple-mono/README.md)

Ghostty خودِ پنجره ترمیناله، نه پوسته داخلش. تم روشن و تیره، شفافیت و فاصله‌های این [قالب](config/ghostty.config) همون ظاهر نو نواره؛ کلید شخصی، اجازه دسترسی یا تنظیم Quick Terminal تو دست نمی‌خوره.

![پنجره Ghostty در دموی نو نوار؛ تم تیره، فونت و فاصله‌ها](assets/ghostty-preview.webp)

## نصب تکی

از پوشه اصلی ریپو:

```bash
./01-base/install plan ghostty
./01-base/install setup ghostty
```

اگر فونت [Maple Mono NF](../03-maple-mono/) رو نداری، جدا نصبش کن. خود Ghostty بدون اون هم باز می‌شه.

## تم رو به Ghostty وصل کن

۱. از منوی **Ghostty → Open Configuration** فایل تنظیمات رو باز کن. اگر از قبل کانفیگ داری، اول ازش کپی بگیر.  
۲. این دستور فقط خطی رو چاپ می‌کنه که باید به فایل تنظیمات اضافه کنی:

```zsh
printf 'config-file = %s/nonavar/ghostty.config\n' "${XDG_CONFIG_HOME:-$HOME/.config}"
```

۳. ذخیره کن و با **⌘⇧,** تنظیمات رو دوباره بخون. بعضی تغییرها توی تب یا پنجره تازه معلوم می‌شن. برای برگشت همون یک خط رو بردار.

### امتحانش کن

یه تب تازه باز کن؛ فونت و فضای دور متن رو نگاه کن. پنجره با تم سیستم بین **Latte** و **Mocha** جابه‌جا می‌شه. برای تنظیم جزئیات، [راهنمای رسمی Ghostty](https://ghostty.org/docs/config) رو ببین.

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۲ - Ghostty

این همون پنجره‌ایه که توش کار می‌کنی: تم روشن و تیره نو نوار، شفافیت و بلر، فونت Maple Mono NF، فاصله‌های خواناتر و آیکن آبی Ghostty. [کانفیگ نو نوار](config/ghostty.config) همه این‌ها رو یه‌جا داره.

![پنجره Ghostty در دموی نو نوار؛ تم تیره، فونت و فاصله‌ها](../../assets/ghostty-preview.webp)

## 📦 نحوه نصب

اگه پایه رو کامل نصب کردی، برو مرحله بعد. برای نصب جدا، این دستور رو از پوشه اصلی نو نوار بزن:

```bash
./01-base/install start ghostty
```

اگه Maple Mono NF رو نداری، [فونت و آیکن‌ها](../03-fonts-and-icons/README.md) رو هم نصب کن.

## تم رو به Ghostty وصل کن

با دستور بالا تم خودش وصل می‌شه؛ لازم نیست فایل تنظیمات رو باز کنی. اگه Ghostty بازه، کامل ببند و دوباره باز کن.

> فایل اصلی حفظ می‌شه و قبل از اضافه شدن خط اتصال ازش بک‌آپ گرفته می‌شه. برای گزینه‌های مشترک، قالب نو نوار موقع اجرا اولویت داره.

## 🖥️ Ghostty رو ترمینال پیش‌فرض کن

توی [Ghostty نسخه ۱.۳ به بعد](https://ghostty.org/docs/install/release-notes/1-3-0)، از منوی **Ghostty → Set Ghostty as Default Terminal App** انتخابش کن. این یه انتخاب جدا توی مک است؛ فایل کانفیگ و نصب‌کننده خودشون عوضش نمی‌کنن.

<details dir="rtl">
<summary dir="rtl">⚡ Quick Terminal و باز شدن موقع ورود</summary>

میان‌بر Quick Terminal توی قالب هست: **Control + کلید بالای Tab**. برای اینکه وقتی مثلاً توی Safari هستی هم کار کنه، Ghostty باید باز باشه و توی **System Settings → Privacy & Security → Accessibility** بهش دسترسی بدی. [راهنمای میان‌برهای Ghostty](https://ghostty.org/docs/config/keybind)

اگه می‌خوای بعد از هر ورود به مک آماده باشه، برو **System Settings → General → Login Items & Extensions → Open at Login**، روی **+** بزن و **Ghostty** رو انتخاب کن. [راهنمای Apple](https://support.apple.com/en-us/guide/mac-help/mh15189/mac)

</details>

---

[مرحله بعد: فونت و آیکن‌ها →](../03-fonts-and-icons/README.md)

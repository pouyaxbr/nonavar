<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۲ - Ghostty

![کاور راهنمای Ghostty](../../assets/ghostty-cover.png)

Ghostty همون پنجره‌ایه که توش کار می‌کنی. [کانفیگ نو نوار](config/ghostty.config) تم روشن و تیره، شفافیت و فاصله‌ها رو یه‌جا می‌چینه.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./01-base/install start ghostty
```

این دستور تم رو به Ghostty وصل می‌کنه و از فایل تنظیماتت بک‌آپ می‌گیره. فایل اصلی می‌مونه؛ گزینه‌های مشترک از قالب نو نوار خونده می‌شن. اگه فونت رو نداری، [فونت و آیکن‌ها](../03-fonts-and-icons/README.md) رو هم نصب کن.

### نصب کل ایستگاه

این دستور فقط ایستگاه پایه ترمینال رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- base
```

### ⚡ نصب آسان پیشنهادی

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
open -a Ghostty
```

اگه قبلاً باز بوده، کامل ببند و دوباره بازش کن تا ظاهر تازه رو ببینی.

## 🖥️ Ghostty رو ترمینال پیش‌فرض کن

توی [Ghostty نسخه ۱.۳ به بعد](https://ghostty.org/docs/install/release-notes/1-3-0)، از منوی **Ghostty → Set Ghostty as Default Terminal App** انتخابش کن. این یه انتخاب جدا توی مک است؛ فایل کانفیگ و نصب‌کننده خودشون عوضش نمی‌کنن.

<details dir="rtl">
<summary dir="rtl">⚡ Quick Terminal و باز شدن موقع ورود</summary>

میان‌بر Quick Terminal توی قالب هست: **Control + کلید بالای Tab**. برای اینکه وقتی مثلاً توی Safari هستی هم کار کنه، Ghostty باید باز باشه و توی **System Settings → Privacy & Security → Accessibility** بهش دسترسی بدی. [راهنمای میان‌برهای Ghostty](https://ghostty.org/docs/config/keybind)

اگه می‌خوای بعد از هر ورود به مک آماده باشه، برو **System Settings → General → Login Items & Extensions → Open at Login**، روی **+** بزن و **Ghostty** رو انتخاب کن. [راهنمای Apple](https://support.apple.com/en-us/guide/mac-help/mh15189/mac)

</details>

---

<p dir="rtl"><a href="../03-fonts-and-icons/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

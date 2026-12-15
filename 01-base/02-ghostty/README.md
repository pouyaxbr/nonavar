<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۲ - Ghostty

![کاور راهنمای Ghostty](../../assets/ghostty-cover.png)

Ghostty همون پنجره‌ایه که هر روز توش دستور می‌زنی. [تنظیمات نو نوار](config/ghostty.config) تم روشن و تیره، شفافیت پنجره، فاصله‌ها و آیکن آبی Dock رو مثل کاور بالا می‌چینه.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./01-base/install start ghostty
```

این دستور Ghostty رو نصب می‌کنه و تنظیمات نو نوار رو بهش وصل می‌کنه. اگه فایل تنظیمات از قبل داشته باشی و لازم باشه تغییر کنه، اول ازش بک‌آپ می‌گیره و خط اتصال رو اضافه می‌کنه؛ بقیه فایل دست‌نخورده می‌مونه. اگر تنظیمی توی هر دو فایل باشه، مقدار نو نوار اعمال می‌شه.

اگر فقط Ghostty رو نصب می‌کنی و Maple Mono NF رو نداری، [راهنمای نصب فونت](../03-fonts-and-icons/README.md) رو هم ببین.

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

اگه Ghostty از قبل بازه، اول با **⌘Q** کامل ببندش و دوباره بازش کن. حالا تم روشن یا تیره رو مطابق تنظیمات مک می‌بینی؛ آیکن تازه هم توی Dock دیده می‌شه، نه Finder.

## 🖥️ تنظیمات اختیاری روی مک

نصب‌کننده این سه مورد رو به‌جات عوض نمی‌کنه:

- **ترمینال پیش‌فرض:** توی Ghostty نسخه ۱.۳ به بعد، از منوی **Ghostty → Set Ghostty as Default Terminal App** انتخابش کن. [راهنمای Ghostty](https://ghostty.org/docs/install/release-notes/1-3-0)
- **Quick Terminal از هر برنامه‌ای:** Ghostty باید باز باشه. از **System Settings → Privacy & Security → Accessibility** بهش دسترسی بده. بعد مثلاً توی Safari، **Ctrl + کلید بک‌تیک** رو بزن؛ روی کیبورد US همون کلید بالای Tabـه. [راهنمای میان‌برهای Ghostty](https://ghostty.org/docs/config/keybind)
- **باز شدن موقع ورود:** برو به **System Settings → General → Login Items & Extensions → Open at Login**، روی **+** بزن و **Ghostty** رو انتخاب کن. [راهنمای Apple](https://support.apple.com/en-us/guide/mac-help/-mh15189/mac)

---

<p dir="rtl"><a href="../03-fonts-and-icons/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

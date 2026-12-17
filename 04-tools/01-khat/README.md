<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به ابزارها</kbd></a></p>

# ۰۱ - خط

![کاور راهنمای خط](../../assets/khat-cover.png)

فایل‌هات رو با خط‌گرد پیدا کن، با خط‌نما بخون، با خط‌نگار ویرایش کن و خروجی دستورها رو به خط‌خوان بده. همه‌ش توی همون ترمینال، با پشتیبانی از متن فارسی و انگلیسی.

نسخهٔ **۲.۰.۰**

- [بستهٔ نصب مک Apple Silicon](https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/khat-v2.0.0-macos-arm64.tar.gz)
- [بستهٔ نصب Debian 13، معماری x86-64](https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/khat-v2.0.0-linux-x86_64.tar.gz)

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب خط، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- tools/khat
```

اگه بستهٔ قبلی خط ۲.۰.۰ رو با نصاب نو نوار نصب کرده باشی، این دستور همون نسخه رو به‌روز می‌کنه و یه کپی از نصب قبلی نگه می‌داره. نصب‌های دیگر خط دست‌نخورده می‌مونن.

### 🧰 نصب کل ایستگاه <kbd>ابزارها</kbd>

این دستور فقط ایستگاه ابزارها رو راه می‌اندازه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- tools
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

وقتی «خط» در دسترس باشه، نو نوار خط نگار رو به‌عنوان ادیتور پیش‌فرض Zsh تنظیم می‌کنه. مثلاً Git برای نوشتن پیام کامیت می‌تونه همون‌جا خط نگار رو باز کنه. `khat FILE` همچنان فایل رو برای خوندن توی خط نما باز می‌کنه. اگه خط نصب نباشه، ادیتور قبلیت عوض نمی‌شه.

## 🧪 یه بار امتحانش کن

بعد از نصب، توی ترمینال این دستور رو بزن تا منوی خط باز بشه. برای پیش‌نمایش تصویری، Ghostty پیشنهاد می‌شه.

```sh
khat
```

## چند دستور دم‌دستی

| می‌خوای چی کار کنی؟ | دستور |
| :--- | :--- |
| منوی اصلی خط رو باز کنی | `khat` |
| پوشه فعلی یا پوشه‌ای که انتخاب کردی رو بگردی | `khat gard [DIR]` |
| فایل رو بخونی | `khat FILE` یا `khat nama FILE` |
| فایل رو ویرایش کنی یا از یه صفحه خالی شروع کنی | `khat negar [FILE]` یا `khat -n [FILE]` |
| خروجی دستور رو در خط‌خوان بخونی | `git diff \| khat khan` |
| تنظیمات خط رو باز کنی | `khat settings` |
| راهنمای انگلیسی و پیش‌نیازها رو ببینی | `khat --help` |

---

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به ابزارها</kbd></a></p>

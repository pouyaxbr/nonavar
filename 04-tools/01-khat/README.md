<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به ابزارها</kbd></a></p>

# ۰۱ - خط

![کاور راهنمای خط](../../assets/khat-cover.png)

فایل‌هات رو بگرد، مارک‌داون فارسی رو با عکس و جدول بخون، و همون‌جا ویرایشش کن؛ لازم نیست از ترمینال بیرون بری.

نسخهٔ فعلی کد: **۱.۰.۱** برای مک Apple Silicon. [کد و دستور ساخت](source/README.md) اینجاست. بستهٔ نصب روی مک تازه هنوز منتشر نشده.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب خط، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- tools/khat
```

اگه خط نصب باشه، دست‌نخورده می‌مونه. نصب روی مک تازه بعد از انتشار بسته و ثبتش توی `release.tsv` در دسترسه.

### 🧰 نصب کل ایستگاه <kbd>ابزارها</kbd>

این دستور فقط ایستگاه ابزارها رو راه می‌اندازه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- tools
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

وقتی «خط» در دسترس باشه، نو نوار خط نگار رو به‌عنوان ادیتور پیش‌فرض Zsh تنظیم می‌کنه. مثلاً Git برای نوشتن پیام کامیت می‌تونه همون‌جا خط نگار رو باز کنه. `khat FILE` همچنان فایل رو برای خوندن توی خط نما باز می‌کنه. اگه خط نصب نباشه، ادیتور قبلیت عوض نمی‌شه.

## 🧪 یه بار امتحانش کن

این باکس فقط [فایل نمونه](example.md) و عکسش رو می‌گیره و توی خط نما بازش می‌کنه. لازم نیست ریپو رو کلون کنی.

```bash
demo="$(mktemp -d)" &&
  curl -fsSL --create-dirs https://raw.githubusercontent.com/pouyaxbr/nonavar/main/04-tools/01-khat/example.md -o "$demo/04-tools/01-khat/example.md" &&
  curl -fsSL --create-dirs https://raw.githubusercontent.com/pouyaxbr/nonavar/main/assets/nonavar-cover.png -o "$demo/assets/nonavar-cover.png" &&
  khat nama "$demo/04-tools/01-khat/example.md"
```

اگه ریپو هنوز خصوصی بود، توی گیت‌هاب از **Code → Download ZIP** بگیرش و `example.md` رو با خط نما باز کن. توی نمونه، متن فارسی، جدول و عکس رو می‌بینی. برای رفتن به خط نگار `e` رو بزن.

## چند دستور دم‌دستی

| می‌خوای چی کار کنی؟ | دستور |
| :--- | :--- |
| منوی اصلی خط رو باز کنی | `khat` |
| پوشه فعلی یا پوشه‌ای که انتخاب کردی رو بگردی | `khat gard [DIR]` |
| فایل رو بخونی | `khat FILE` یا `khat nama FILE` |
| فایل رو ویرایش کنی یا از یه صفحه خالی شروع کنی | `khat negar [FILE]` یا `khat -n [FILE]` |
| راهنمای انگلیسی و پیش‌نیازها رو ببینی | `khat --help` |

---

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به ابزارها</kbd></a></p>

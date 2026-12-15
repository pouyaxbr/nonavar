<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# جست‌وجو داخل فایل‌ها

![کاور راهنمای # جست‌وجو داخل فایل‌ها](../../assets/guide-ripgrep.png)

اسم فایل یادت نیست ولی یه تکه از متنش رو می‌دونی؟ `rg` توی خود فایل‌ها دنبالش می‌گرده.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب ریپ‌گرپ، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- boosters/ripgrep
```

### 🧰 نصب کل ایستگاه <kbd>بوسترها</kbd>

این دستور فقط ایستگاه بوسترها رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- boosters
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
rg -n 'Homebrew' README.md
```

از ریشه نو نوار بزن. خط‌های مطابق و شماره‌شون رو می‌بینی. `rg` به‌طور پیش‌فرض فایل‌های مخفی و موارد ignoreشده رو رد می‌کنه.

## چند دستور دم‌دستی

| چی می‌خوای؟ | دستور |
| --- | --- |
| شماره خط | `rg -n 'متن' .` |
| بی‌توجه به کوچیک و بزرگ بودن حروف | `rg -i 'متن' .` |
| فقط اسم فایل‌ها | `rg -l 'متن' .` |

---

<p dir="rtl"><a href="../04-bat/README.md"><kbd>راهنمای بعدی: بت ↪</kbd></a></p>

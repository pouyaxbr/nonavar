<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۱ - گیت

![کاور راهنمای گیت](../../assets/guide-git.png)

قبل از اینکه تغییری رو ثبت کنی، سریع می‌بینی چه فایل‌هایی عوض شدن و چی هنوز ثبت نشده.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب گیت، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev/git
```

### 🧰 نصب کل ایستگاه <kbd>الزامات توسعه</kbd>

این دستور فقط ایستگاه الزامات توسعه رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
git status --short
```

توی پوشه یه پروژه Git بزن. اگه هیچ خروجی نداشت، یعنی تغییر ثبت‌نشده‌ای نداری.

---

<p dir="rtl"><a href="../02-github-cli/README.md"><kbd>راهنمای بعدی: گیت‌هاب سی‌ال‌آی ↪</kbd></a></p>

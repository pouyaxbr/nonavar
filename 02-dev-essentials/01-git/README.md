<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۱ - گیت

![کاور راهنمای گیت](../../assets/guide-git.png)

قبل از اینکه تغییری رو ثبت کنی، سریع می‌بینی چه فایل‌هایی عوض شدن و چی هنوز ثبت نشده.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./02-dev-essentials/install install git
```

نصب تکی تنظیمات Git یا ریموت پروژه‌هات رو عوض نمی‌کنه.

### نصب کل ایستگاه

این دستور فقط ایستگاه الزامات توسعه رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- dev
```

### ⚡ نصب آسان پیشنهادی

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
git status --short
```

توی پوشه یه پروژه Git بزن. اگه هیچ خروجی نداشت، یعنی تغییر ثبت‌نشده‌ای نداری.

---

<p dir="rtl"><a href="../02-github-cli/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

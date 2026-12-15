<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۲ - GitHub CLI

![کاور راهنمای GitHub CLI](../../assets/guide-github-cli.png)

برای دیدن درخواست‌های ادغام پروژه لازم نیست یه تب تازه باز کنی؛ از توی همون ترمینال ببینشون.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./02-dev-essentials/install install github-cli
```

برای دستورهای حساب و ریپو، اول با `gh auth login` وارد شو.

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
gh pr list
```

بعد از ورود، این رو توی پوشه یه ریپوی GitHub بزن. درخواست‌های باز رو می‌بینی؛ چیزی تغییر نمی‌کنه.

## چند دستور دم‌دستی

| چی می‌خوای؟ | دستور |
| --- | --- |
| ورود به حساب | `gh auth login` |
| دیدن وضعیت ورود | `gh auth status` |
| دیدن درخواست‌های ادغام | `gh pr list` |

---

<p dir="rtl"><a href="../03-node/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

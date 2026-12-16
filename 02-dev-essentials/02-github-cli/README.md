<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۲ - GitHub CLI

![کاور راهنمای GitHub CLI](../../assets/guide-github-cli.png)

برای دیدن درخواست‌های ادغام پروژه لازم نیست یه تب تازه باز کنی؛ از توی همون ترمینال ببینشون.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب گیت‌هاب سی‌ال‌آی، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev/github-cli
```

برای دسترسی به حساب و ریپوها، اول با `gh auth login` وارد شو.

### 🧰 نصب کل ایستگاه <kbd>الزامات توسعه</kbd>

این دستور فقط ایستگاه الزامات توسعه رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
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

<p dir="rtl"><a href="../03-node/README.md"><kbd>راهنمای بعدی: نود جی‌اس ↪</kbd></a></p>

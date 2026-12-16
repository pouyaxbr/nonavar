<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۴ - pnpm

![کاور راهنمای pnpm](../../assets/guide-pnpm.png)

وابستگی‌های پروژه رو نصب کن، بدون اینکه برای هر پروژه دوباره همه بسته‌های یکسان رو کپی کنی.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب پی‌ان‌پی‌ام، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev/pnpm
```

پن‌پی‌ام به [نود جی‌اس](../03-node/README.md) نیاز داره.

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
pnpm list --depth 0
```

توی یک پروژه pnpm بزن تا وابستگی‌های مستقیم همون پروژه رو ببینی.

---

<p dir="rtl"><a href="../05-python/README.md"><kbd>راهنمای بعدی: پایتون ↪</kbd></a></p>

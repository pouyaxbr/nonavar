<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۴ - pnpm

![کاور راهنمای pnpm](../../assets/guide-pnpm.png)

وابستگی‌های پروژه رو نصب کن، بدون اینکه برای هر پروژه دوباره همه بسته‌های یکسان رو کپی کنی.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./02-dev-essentials/install install pnpm
```

پن‌پی‌ام برای کار کردن به [Node.js](../03-node/README.md) نیاز داره.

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
pnpm list --depth 0
```

توی یک پروژه pnpm بزن تا وابستگی‌های مستقیم همون پروژه رو ببینی.

---

<p dir="rtl"><a href="../05-python/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

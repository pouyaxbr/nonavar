<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# یه مثال کوتاه به جای راهنمای بلند

![کاور راهنمای # یه مثال کوتاه به جای راهنمای بلند](../../assets/guide-tldr.png)

اگه شکل درست یه دستور یادت نیست، `tldr` به‌جای یه راهنمای بلند چندتا مثال نشونت می‌ده. اسم بسته‌ش توی Homebrew `tlrc`ـه.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./03-boosters/install setup tldr
```

### نصب کل ایستگاه

این دستور فقط ایستگاه بوسترها رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- boosters
```

### ⚡ نصب آسان پیشنهادی

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
tldr tar
```

باید چند مثال برای باز کردن و ساختن آرشیو ببینی. برای گرفتن راهنماها ممکنه بار اول اینترنت لازم باشه.

---

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۵ - Starship

![کاور راهنمای Starship](../../assets/guide-starship.png)

[قالب Starship نو نوار](config/starship.toml) مسیر رو همون اول نشون می‌ده. توی پروژه Git، شاخه و وضعیت تغییرها هم کنارش پیدا می‌شن.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./01-base/install start starship
```

بعد نصب یه تب تازه باز کن. اگر Starship رو از قبل جدا فعال کردی، هم‌زمان از دو راه اجراش نکن.

### نصب کل ایستگاه

این دستور فقط ایستگاه پایه ترمینال رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- base
```

### ⚡ نصب آسان پیشنهادی

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
starship prompt
```

این رو توی یه پروژه Git بزن؛ مسیر و شاخه رو توی خروجی ببین.

---

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

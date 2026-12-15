<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# خواندن کد با رنگ

![کاور راهنمای # خواندن کد با رنگ](../../assets/guide-bat.png)

همون `cat` رو بزن تا محتوا با رنگ و شماره خط باز شه، بدون اینکه وارد ویرایشگر بشی.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./03-boosters/install setup bat
```

`setup` تنظیمات رو آماده می‌کنه. اگر لودر نو نوار فعاله، یه تب تازه باز کن؛ اگه نه، همون دستور رو با `start` به‌جای `setup` بزن تا تنظیمات به Zsh وصل بشن.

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
cat README.md
```

توی پوشه نو نوار امتحان کن. اگه صفحه‌بندی باز شد، با `q` برگرد. برای متن خام هم `command cat` در دسترسه.

---

<p dir="rtl"><a href="../05-atuin/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

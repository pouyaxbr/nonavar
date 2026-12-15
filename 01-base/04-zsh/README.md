<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۴ - Zsh

![کاور راهنمای Zsh](../../assets/guide-zsh.png)

چند حرف اول مسیر رو بزن تا Tab بقیه‌ش رو کامل کنه. پیشنهادهای تاریخچه و رنگ دستورها هم توی همون پوسته مک فعال می‌شن.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./01-base/install start zsh
```

بعد از نصب یه تب تازه باز کن. اگه همین افزونه‌ها رو از قبل جدا فعال کردی، هم‌زمان دو نسخه رو بارگذاری نکن.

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
cd ~/Doc
```

این خط رو تایپ کن، ولی Enter نزن. Tab رو بزن تا مسیر `Documents` کامل بشه.

---

<p dir="rtl"><a href="../05-starship/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

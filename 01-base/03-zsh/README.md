<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۳ - Zsh

![کاور راهنمای Zsh](../../assets/guide-zsh.png)

هر بار لازم نیست مسیر رو تا آخر تایپ کنی یا دستور دیروز رو از نو بنویسی. Tab مسیر رو کامل می‌کنه، پیشنهاد خاکستری ادامه دستور قبلی رو نشون می‌ده، و رنگ‌ها کمک می‌کنن قبل از Enter راحت‌تر بخونیش.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب افزونه‌های زدشل، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- base/zsh
```

### 🧰 نصب کل ایستگاه <kbd>پایه ترمینال</kbd>

این دستور فقط ایستگاه پایه ترمینال رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- base
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

---

<p dir="rtl"><a href="../04-starship/README.md"><kbd>راهنمای بعدی: استارشیپ ↪</kbd></a></p>

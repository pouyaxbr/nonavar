<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۳ - فونت و آیکن‌ها

![کاور راهنمای فونت و آیکن‌ها](../../assets/guide-fonts-and-icons.png)

Maple Mono NF ستون‌ها رو مرتب نگه می‌داره و آیکن‌های پوشه و شاخه رو هم داخل خود فونت داره؛ لازم نیست آیکن جدا نصب کنی.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./01-base/install setup fonts
```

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

توی **Font Book** دنبال **Maple Mono NF** بگرد. اگر تم نو نوار روی Ghostty فعاله، پنجره رو دوباره باز کن تا فونت جدید رو ببینی.

---

<p dir="rtl"><a href="../04-zsh/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

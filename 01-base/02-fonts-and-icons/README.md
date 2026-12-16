<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۲ - فونت و آیکن‌ها

![کاور راهنمای فونت و آیکن‌ها](../../assets/guide-fonts-and-icons.png)

Maple Mono NF ستون‌ها رو مرتب نگه می‌داره و آیکن‌های پوشه و شاخه رو هم داخل خود فونت داره؛ لازم نیست آیکن جدا نصب کنی.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب فونت و آیکن‌ها، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base/fonts-and-icons
```


### 🧰 نصب کل ایستگاه <kbd>پایه ترمینال</kbd>

این دستور فقط ایستگاه پایه ترمینال رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

---

<p dir="rtl"><a href="../03-zsh/README.md"><kbd>راهنمای بعدی: زدشل ↪</kbd></a></p>

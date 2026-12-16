<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۴ - Starship

![کاور راهنمای Starship](../../assets/guide-starship.png)

یه نگاه به خط فرمان کافیه تا بفهمی کجایی و تو چه شاخه‌ای کار می‌کنی: توی کاور، کپسول آبی مسیر پوشه‌ست، صورتی شاخه Git و زرد وضعیت فایل‌ها. `✘` یعنی فایلی حذف شده، `!` یعنی فایلی تغییر کرده و `?` یعنی فایل تازه‌ای هست که Git هنوز دنبالش نمی‌کنه.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب استارشیپ، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base/starship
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

<p dir="rtl"><a href="../05-ghostty/README.md"><kbd>راهنمای بعدی: گوستی ↪</kbd></a></p>

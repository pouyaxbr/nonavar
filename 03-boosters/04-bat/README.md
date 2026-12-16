<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# خواندن کد با رنگ

![کاور راهنمای # خواندن کد با رنگ](../../assets/guide-bat.png)

همون `cat` رو بزن تا محتوا با رنگ و شماره خط باز شه، بدون اینکه وارد ویرایشگر بشی.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب بت، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters/bat
```


### 🧰 نصب کل ایستگاه <kbd>بوسترها</kbd>

این دستور فقط ایستگاه بوسترها رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
cat README.md
```

توی پوشه نو نوار امتحان کن. اگه صفحه‌بندی باز شد، با `q` برگرد. برای متن خام هم `command cat` در دسترسه.

---

<p dir="rtl"><a href="../05-atuin/README.md"><kbd>راهنمای بعدی: اتوین ↪</kbd></a></p>

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# برگشت سریع به پوشه‌ها

![کاور راهنمای # برگشت سریع به پوشه‌ها](../../assets/guide-zoxide.png)

اسم پوشه رو بزن، نه کل آدرسش. zoxide مسیرهایی رو که می‌ری یاد می‌گیره.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب زوکساید، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters/zoxide
```


### 🧰 نصب کل ایستگاه <kbd>بوسترها</kbd>

این دستور فقط ایستگاه بوسترها رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
cd ~/Documents
zoxide add "$PWD"
cd ~
z Documents
```

باید برگردی به Documents. این یه میان‌بر ثابتی که از قبل تعریف شده نیست: zoxide مقصدها رو یاد می‌گیره.

---

<p dir="rtl"><a href="../02-eza/README.md"><kbd>راهنمای بعدی: ایزا ↪</kbd></a></p>

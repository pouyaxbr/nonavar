<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# فایل‌ها با آیکن، بدون دستور تازه

![کاور راهنمای # فایل‌ها با آیکن، بدون دستور تازه](../../assets/guide-eza.png)

همون `ls` رو بزن؛ پوشه‌ها اول می‌آن و با رنگ و آیکن راحت‌تر از فایل‌ها جدا می‌شن.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب ایزا، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters/eza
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
ls
```

توی یه پوشه که هم فایل داره هم زیرپوشه امتحانش کن. آیکن‌ها به Nerd Font نیاز دارن؛ `command ls` هنوز همون دستور خود مکه.

---

<p dir="rtl"><a href="../03-ripgrep/README.md"><kbd>راهنمای بعدی: ریپ‌گرپ ↪</kbd></a></p>

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# فایل‌ها با آیکن، بدون دستور تازه

![کاور راهنمای # فایل‌ها با آیکن، بدون دستور تازه](../../assets/guide-eza.png)

همون `ls` رو بزن؛ پوشه‌ها اول می‌آن و با رنگ و آیکن راحت‌تر از فایل‌ها جدا می‌شن.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./03-boosters/install setup eza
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
ls
```

توی یه پوشه که هم فایل داره هم زیرپوشه امتحانش کن. آیکن‌ها به Nerd Font نیاز دارن؛ `command ls` هنوز همون دستور خود مکه.

---

<p dir="rtl"><a href="../03-ripgrep/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

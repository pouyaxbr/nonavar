<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# جست‌وجو در دستورهای قبلی

![کاور راهنمای # جست‌وجو در دستورهای قبلی](../../assets/guide-atuin.png)

دستوری که قبلاً زدی گم نمی‌شه؛ با `Ctrl+R` از توی تاریخچه پیداش کن.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./03-boosters/install setup atuin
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
echo nonavar-check
```

بعد `Ctrl+R` رو بزن و `nonavar-check` رو جست‌وجو کن. نو نوار حساب نمی‌سازه، همگام‌سازی فعال نمی‌کنه و تاریخچه قبلی رو خودکار وارد نمی‌کنه.

---

<p dir="rtl"><a href="../06-delta/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

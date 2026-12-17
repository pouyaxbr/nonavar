<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# جست‌وجو در دستورهای قبلی

![کاور راهنمای # جست‌وجو در دستورهای قبلی](../../assets/guide-atuin.png)

دستوری که قبلاً زدی گم نمی‌شه؛ فلش بالا `↑` رو بزن و از توی تاریخچه پیداش کن. `Ctrl+R` هم همون جست‌وجو رو باز می‌کنه.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب اتوین، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters/atuin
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
echo nonavar-check
```

بعد فلش بالا `↑` رو بزن و `nonavar-check` رو جست‌وجو کن. نو نوار حساب نمی‌سازه، همگام‌سازی فعال نمی‌کنه و تاریخچه قبلی رو خودکار وارد نمی‌کنه.

---

<p dir="rtl"><a href="../06-tldr/README.md"><kbd>راهنمای بعدی: تی‌ال‌دی‌آر ↪</kbd></a></p>

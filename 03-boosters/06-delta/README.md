<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به بوسترها</kbd></a></p>

# تغییرات Git رو راحت‌تر ببین

![کاور راهنمای # تغییرات Git رو راحت‌تر ببین](../../assets/guide-delta.png)

توی دیف سریع‌تر بفهم چی حذف یا اضافه شده. نو نوار تنظیم Git رو خودش عوض نمی‌کنه.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب دلتا، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters/delta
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

برای اینکه `git diff` معمولی خروجی رو با دلتا نشون بده، یک‌بار این دستور رو بزن:

```bash
git config --global pager.diff delta
```

---

<p dir="rtl"><a href="../07-tldr/README.md"><kbd>راهنمای بعدی: تی‌ال‌دی‌آر ↪</kbd></a></p>

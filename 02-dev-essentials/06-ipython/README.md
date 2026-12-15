<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۶ - IPython

![کاور راهنمای IPython](../../assets/guide-ipython.png)

ایده‌هات رو با پایتون همون‌جا امتحان کن، بدون اینکه هر بار یه فایل بسازی.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب آی‌پایتون، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- dev/ipython
```

### 🧰 نصب کل ایستگاه <kbd>الزامات توسعه</kbd>

این دستور فقط ایستگاه الزامات توسعه رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- dev
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
ipython -c 'print(sum([10, 14]))'
```

باید `24` ببینی. اگر می‌خوای به بسته‌های یه محیط مجازی دسترسی داشته باشی، IPython رو داخل همون محیط اجرا کن.

---

<p dir="rtl"><a href="../07-docker/README.md"><kbd>راهنمای بعدی: داکر ↪</kbd></a></p>

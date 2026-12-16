<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۶ - IPython

![کاور راهنمای IPython](../../assets/guide-ipython.png)

ایده‌هات رو با پایتون همون‌جا امتحان کن، بدون اینکه هر بار یه فایل بسازی.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب آی‌پایتون، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev/ipython
```

### 🧰 نصب کل ایستگاه <kbd>الزامات توسعه</kbd>

این دستور فقط ایستگاه الزامات توسعه رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
ipython
```

وقتی `In [1]:` رو دیدی، `items = [10, 14]` رو بزن. توی خط بعد `sum(items)` رو بزن تا `24` رو ببینی. آی‌پایتون مقدار `items` رو از خط قبل نگه می‌داره؛ لازم نیست یه فایل بسازی. برای خروج `exit` رو بزن.

---

<p dir="rtl"><a href="../07-docker/README.md"><kbd>راهنمای بعدی: داکر ↪</kbd></a></p>

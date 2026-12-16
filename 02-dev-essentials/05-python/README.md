<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۵ - پایتون

![کاور راهنمای پایتون](../../assets/guide-python.png)

یه حساب کوچک یا یه اسکریپت پایتون رو همون‌جا اجرا کن؛ برای هر پروژه هم می‌تونی وابستگی‌هاش رو جدا نگه داری.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب پایتون، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- dev/python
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
python3 -m venv .venv
.venv/bin/python --version
```

توی پوشه یه پروژه تازه بزن. `.venv` محیط جدا همون پروژه‌ست و خط دوم نسخه پایتونش رو نشون می‌ده.

---

<p dir="rtl"><a href="../06-ipython/README.md"><kbd>راهنمای بعدی: آی‌پایتون ↪</kbd></a></p>

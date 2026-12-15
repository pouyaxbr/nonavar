<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۵ - پایتون

![کاور راهنمای پایتون](../../assets/guide-python.png)

یه حساب کوچک یا یه اسکریپت پایتون رو همون‌جا اجرا کن؛ برای هر پروژه هم می‌تونی وابستگی‌هاش رو جدا نگه داری.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./02-dev-essentials/install setup python
```

`setup` تنظیمات نسخه نو نوار رو آماده می‌کنه. اگه لودر نو نوار فعاله، یه تب تازه باز کن. اگه هنوز فعال نیست، برای همین تب می‌تونی این رو بزنی:

```bash
source "${XDG_CONFIG_HOME:-$HOME/.config}/nonavar/load.zsh"
```

نسخه‌ای که خود پروژه مشخص کرده همچنان اولویت داره.

### نصب کل ایستگاه

این دستور فقط ایستگاه الزامات توسعه رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- dev
```

### ⚡ نصب آسان پیشنهادی

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
python3 -c 'print(2 + 2)'
```

باید `4` ببینی. برای پروژه‌ها بهتره بسته‌ها رو توی محیط مجازی همون پروژه نصب کنی.

---

<p dir="rtl"><a href="../06-ipython/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۱ - Homebrew

![کاور راهنمای Homebrew](../../assets/guide-homebrew.png)

نصب و آپدیت برنامه‌ها و ابزارهای ترمینال رو از یه جا انجام بده، به‌جای اینکه برای هر کدوم دنبال یه نصب‌کننده بگردی.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب هوم‌برو، این باکس رو کپی کن و توی ترمینال بزن.

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

اگه بعد نصب بخش **Next steps** ظاهر شد، دستورهای همون بخش رو بزن تا ترمینال `brew` رو بشناسه.

### 🧰 نصب کل ایستگاه <kbd>پایه ترمینال</kbd>

این دستور فقط ایستگاه پایه ترمینال رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.0.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
brew --version
```

اگه شماره نسخه رو دیدی، Homebrew آماده‌ست.

---

<p dir="rtl"><a href="../02-fonts-and-icons/README.md"><kbd>راهنمای بعدی: فونت و آیکن‌ها ↪</kbd></a></p>

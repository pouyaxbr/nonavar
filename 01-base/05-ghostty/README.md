<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به پایه ترمینال</kbd></a></p>

# ۰۵ - Ghostty

![کاور راهنمای Ghostty](../../assets/ghostty-cover.png)

گوستی همون پنجره‌ایه که هر روز توش دستور می‌زنی. نو نوار تم روشن و تیره، شفافیت پنجره، فاصله‌ها و آیکن آبی رو مثل کاور بالا می‌چینه.

## 📦 نحوه نصب

### 🧩 نصب تکی

این باکس رو توی ترمینال بزن تا گوستی با ظاهر نو نوار نصب بشه. فونت و خط فرمانی که توی کاور می‌بینی جدا آماده می‌شن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base/ghostty
```

### 🧰 نصب کل ایستگاه <kbd>پایه ترمینال</kbd>

این دستور فقط ایستگاه پایه ترمینال رو نصب می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base
```

### ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره تا پیش‌نیازها اول آماده بشن. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

## 🧪 یه بار امتحانش کن

```bash
open -a Ghostty
```

## 🖥️ تنظیمات اختیاری روی مک

- **ترمینال پیش‌فرض:** توی منوی **Ghostty** بزن **Set Ghostty as Default Terminal App**.
- **ترمینال سریع:** گوستی باز باشه. از **System Settings → Privacy & Security → Accessibility** بهش دسترسی بده. بعد با **Ctrl + کلید بک‌تیک** حتی از توی یه برنامه دیگه هم بازش کن.
- **باز شدن موقع ورود:** توی **System Settings → General → Login Items & Extensions**، گوستی رو به **Open at Login** اضافه کن.

---

<p dir="rtl"><a href="../../02-dev-essentials/README.md"><kbd>راهنمای بعدی: الزامات توسعه ↪</kbd></a></p>

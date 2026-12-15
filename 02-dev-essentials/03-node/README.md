<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۳ - Node و npm

![کاور راهنمای Node و npm](../../assets/guide-node.png)

با Node.js جاوااسکریپت رو بیرون مرورگر اجرا کن؛ npm هم باهاش میاد.

## 📦 نحوه نصب

### نصب همین ابزار

از پوشه اصلی نو نوار بزن:

```bash
./02-dev-essentials/install setup node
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
node -e 'console.log(2 + 2)'
```

باید `4` ببینی. `npm --version` هم نصب npm رو چک می‌کنه.

---

<p dir="rtl"><a href="../04-pnpm/README.md"><kbd>راهنمای بعدی ↪</kbd></a></p>

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به الزامات توسعه</kbd></a></p>

# ۰۳ - Node و npm

![کاور راهنمای Node و npm](../../assets/guide-node.png)

با Node.js جاوااسکریپت رو بیرون مرورگر اجرا کن؛ npm هم باهاش میاد.

## 📦 نحوه نصب

### 🧩 نصب تکی

برای نصب نود جی‌اس، این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- dev/node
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
node -e 'console.log(2 + 2)'
```

باید `4` ببینی. `npm --version` هم نصب npm رو چک می‌کنه.

---

<p dir="rtl"><a href="../04-pnpm/README.md"><kbd>راهنمای بعدی: پی‌ان‌پی‌ام ↪</kbd></a></p>

<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به نو نوار</kbd></a></p>

# ۰۱ - پایه ترمینال

اینجا پنجره و خط فرمان رو می‌چینیم تا ترمینال هم خوش‌دست‌تر بشه، هم خوش‌قیافه‌تر.

![یه نگاه به پنجره ترمینال نو نوار](02-ghostty/assets/ghostty-preview.webp)

| چیزی که نصب می‌شه | کاری که انجام می‌ده |
| :--- | :--- |
| [Homebrew](01-homebrew/README.md) | برنامه‌ها و ابزارها رو نصب می‌کنه. |
| [Ghostty](02-ghostty/README.md) | پنجره ترمینال با تم روشن و تیره نو نوار |
| [فونت و آیکن‌ها](03-fonts-and-icons/README.md) | Maple Mono NF؛ متن هم‌عرض و آیکن‌های پوشه و شاخه |
| [افزونه‌های Zsh](04-zsh/README.md) | مسیر رو با Tab کامل می‌کنن و موقع تایپ دستور پیشنهاد می‌دن. |
| [Starship](05-starship/README.md) | مسیر پوشه و وضعیت Git رو کنار خط فرمان نشون می‌ده. |

## 🧱 نصب پایه ترمینال

این دستور Homebrew، Ghostty، فونت و آیکن‌ها، افزونه‌های Zsh و Starship رو آماده می‌کنه.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer" -- base
```

📌 فقط یکی رو می‌خوای؟ از جدول بالا روی اسمش بزن تا دستور نصب تکی‌ش رو ببینی.

## ⚡ نصب آسان پیشنهادی

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

---

<p dir="rtl"><a href="../02-dev-essentials/README.md"><kbd>مرحله بعد: الزامات توسعه</kbd></a></p>

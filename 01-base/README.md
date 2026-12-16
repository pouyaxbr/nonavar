<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به نو نوار</kbd></a></p>

# ۰۱ - پایه ترمینال

![پنج جزء پایه ترمینال نو نوار](../assets/base-cover.png)

اینجا پنجره و خط فرمان رو می‌چینیم تا ترمینال هم خوش‌دست‌تر بشه، هم خوش‌قیافه‌تر.

| چیزی که نصب می‌شه | کاری که انجام می‌ده |
| :--- | :--- |
| [Homebrew](01-homebrew/README.md) | برنامه‌ها و ابزارها رو نصب می‌کنه. |
| [فونت و آیکن‌ها](02-fonts-and-icons/README.md) | Maple Mono NF؛ متن هم‌عرض و آیکن‌های پوشه و شاخه |
| [افزونه‌های Zsh](03-zsh/README.md) | مسیر رو با Tab کامل می‌کنن و موقع تایپ دستور پیشنهاد می‌دن. |
| [Starship](04-starship/README.md) | مسیر پوشه و وضعیت Git رو کنار خط فرمان نشون می‌ده. |
| [Ghostty](05-ghostty/README.md) | پنجره ترمینال با تم روشن و تیره نو نوار |

## 🧰 نصب کل ایستگاه <kbd>پایه ترمینال</kbd>

این دستور به‌ترتیب Homebrew، فونت و آیکن‌ها، افزونه‌های Zsh، استارشیپ و در آخر گوستی رو آماده می‌کنه. اگه دستی پیش می‌ری، از همین ترتیب جدول برو. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- base
```

📌 فقط یکی رو می‌خوای؟ از جدول بالا روی اسمش بزن تا دستور نصب تکی‌ش رو ببینی.

## ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

---

<p dir="rtl"><a href="../02-dev-essentials/README.md"><kbd>مرحله بعد: الزامات توسعه</kbd></a></p>

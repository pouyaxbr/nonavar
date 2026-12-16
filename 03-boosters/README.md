<p dir="rtl"><a href="../README.md"><kbd>↩ برگشت به نو نوار</kbd></a></p>

# ۰۳ - بوسترها

![میان‌برهای نو نوار برای گشتن، پیدا کردن و خواندن فایل‌ها](../assets/boosters-cover.png)

کارای تکراری ترمینال رو کوتاه‌تر می‌کنیم تا زودتر برسی سر اصل کار.

| چیزی که نصب می‌شه | کاری که انجام می‌ده |
| :--- | :--- |
| [zoxide](01-zoxide/README.md) | برگشت سریع به پوشه‌ها |
| [eza](02-eza/README.md) | فایل‌ها با آیکن، بدون دستور تازه |
| [ripgrep](03-ripgrep/README.md) | جست‌وجو داخل فایل‌ها |
| [bat](04-bat/README.md) | خواندن کد با رنگ |
| [atuin](05-atuin/README.md) | جست‌وجو در دستورهای قبلی |
| [delta](06-delta/README.md) | تغییرات Git رو راحت‌تر ببین |
| [tldr](07-tldr/README.md) | یه مثال کوتاه به جای راهنمای بلند |

## 🧰 نصب کل ایستگاه <kbd>بوسترها</kbd>

این دستور ابزارهای پرش بین پوشه‌ها، جست‌وجو، خواندن فایل‌ها و دیدن تغییرات Git رو آماده می‌کنه. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer" -- boosters
```

📌 فقط یکی رو می‌خوای؟ از جدول بالا روی اسمش بزن تا دستور نصب تکی‌ش رو ببینی.

## ⚡ نصب آسان پیشنهادی <kbd>پکیج نو نوار</kbd>

برای نصب کامل نو نوار این راه رو پیشنهاد می‌کنیم: خودش چهار ایستگاه رو به‌ترتیب جلو می‌بره. این باکس رو کپی کن و توی ترمینال بزن.

```bash
installer=$(/usr/bin/curl -fsSL https://github.com/pouyaxbr/nonavar/releases/download/v1.1.0/nonavar-bootstrap.sh) && /bin/bash -c "$installer"
```

---

<p dir="rtl"><a href="../04-tools/README.md"><kbd>مرحله بعد: ابزارها</kbd></a></p>

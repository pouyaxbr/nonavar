# ۰۲ - الزامات توسعه

[برگشت به نو نوار](../README.md)

وقتی از ظاهر ترمینال رد شدی و وقت راه انداختن یه پروژه‌ست، این ایستگاه رو بردار.

| برای این کار | ابزار |
| :--- | :--- |
| نسخه‌بندی و کار با GitHub | Git و GitHub CLI |
| پروژه‌های جاوااسکریپت | Node.js 24، npm و pnpm |
| پایتون و آزمایش تعاملی | Python 3.14 و IPython |
| سرویس محلی یا کانتینر | Docker Desktop، جدا از نصب پیش‌فرض |

## راه‌اندازی

از پوشه اصلی نو نوار:

```bash
./install.sh plan dev
./install.sh setup dev
```

اگه قبلاً [لودر نو نوار](../01-base/README.md) رو فعال کردی، یه تب تازه باز کن تا مسیرهای Node و Python این ایستگاه رو بگیره. اگر نه، برای همین تب می‌تونی لودر رو دستی بخونی:

```zsh
source "${XDG_CONFIG_HOME:-$HOME/.config}/nonavar/load.zsh"
node -v
npm -v
pnpm -v
python3 --version
ipython --version
git --version
gh --version
```

پکیج‌منیجر رو از روی خود پروژه انتخاب کن. اگر `package-lock.json` داره، از npm استفاده کن؛ اگر `pnpm-lock.yaml` داره، pnpm. پوشه یه پروژه قدیمی رو فقط به خاطر ظاهر خروجی از یکی به اون یکی نبر. برای پایتون هم وابستگی‌های هر پروژه رو توی محیط جداگانه خودش نصب کن.

## فقط اگه پروژه Docker می‌خواد

```bash
./install.sh install docker
```

برای اجرای کانتینرها، بعد از نصب خودت Docker Desktop رو باز کن. نو نوار برنامه رو اجرا نمی‌کنه، حساب نمی‌سازه و کانتینر یا دیتای قبلی رو تغییر نمی‌ده. ورود به GitHub CLI هم جداست و با انتخاب خودته: `gh auth login`.

[فهرست بسته‌های توسعه](Brewfile) · [فهرست Docker](Brewfile.docker) · [بعدی: بوسترها](../03-boosters/README.md)

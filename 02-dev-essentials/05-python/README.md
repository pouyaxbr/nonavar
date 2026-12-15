# ۰۵ - پایتون

[برگشت به الزامات توسعه](../README.md)

برای اسکریپت‌ها، ابزارهای توسعه و پروژه‌های داده، این ایستگاه Python 3.14 رو کنار نسخه‌های دیگه نصب می‌کنه.

## نصب تکی

از پوشه اصلی نو نوار:

```bash
./02-dev-essentials/install plan python
./02-dev-essentials/install setup python
```

[فهرست نصب](Brewfile) و [تنظیم مسیر](config/0205-python.zsh) جدا هستن. تا وقتی لودر رو فعال نکردی، مسیر پیش‌فرض شل عوض نمی‌شه. برای امتحان توی همین تب:

```zsh
source "${XDG_CONFIG_HOME:-$HOME/.config}/nonavar/load.zsh"
python3 --version
```

## وابستگی هر پروژه سر جای خودش

تو پوشه پروژه، اگه از قبل محیط مجازی نداری:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip --version
```

برای خروج از محیط هم `deactivate` رو بزن. نسخه پایتون موردنیاز پروژه به تنظیم پیش‌فرض این کیت اولویت داره.

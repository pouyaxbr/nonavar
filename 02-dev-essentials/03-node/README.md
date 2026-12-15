# ۰۳ - Node و npm

[برگشت به الزامات توسعه](../README.md)

Node.js جاوااسکریپت رو بیرون از مرورگر اجرا می‌کنه؛ npm هم ابزار مدیریت بسته‌ست که همراه Node میاد. نو نوار شاخه ۲۴ رو نصب می‌کنه، نه یه نسخه جدا از npm.

## نصب تکی

از پوشه اصلی نو نوار:

```bash
./02-dev-essentials/install plan node
./02-dev-essentials/install setup node
```

| فایل | چه کاری می‌کنه؟ |
| :--- | :--- |
| [Brewfile](Brewfile) | Node.js 24 رو نصب می‌کنه |
| [تنظیم مسیر](config/0203-node.zsh) | توی شل تعاملی نو نوار، Node نصب‌شده رو قابل پیدا کردن می‌کنه |

اگه قبلاً [لودر نو نوار](../../01-base/README.md) رو فعال کردی، یه تب تازه باز کن. برای امتحان فقط توی همین تب:

```zsh
source "${XDG_CONFIG_HOME:-$HOME/.config}/nonavar/load.zsh"
node -v
npm -v
```

تو پروژه‌ای که `package-lock.json` داره، معمولاً `npm ci` وابستگی‌ها رو طبق همون فایل نصب می‌کنه. اگه پروژه نسخه مشخص Node خواسته، همون نسخه ملاکه.

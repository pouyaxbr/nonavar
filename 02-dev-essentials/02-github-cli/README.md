# ۰۲ - GitHub CLI

[برگشت به الزامات توسعه](../README.md)

`git` تاریخچه پروژه رو مدیریت می‌کنه؛ `gh` کمک می‌کنه از توی همون ترمینال ریپو، ایشو و PR روی گیت‌هاب رو ببینی.

## نصب تکی

از پوشه اصلی نو نوار:

```bash
./02-dev-essentials/install plan github-cli
./02-dev-essentials/install install github-cli
gh --version
```

[فهرست نصب همین ابزار](Brewfile) فقط CLI رو نصب می‌کنه؛ وارد حساب کسی نمی‌شه. اگه خودت خواستی وصلش کنی:

```bash
gh auth login
gh auth status
```

بعدش توی یه ریپوی متصل به گیت‌هاب، `gh pr list` رو بزن تا فهرست PRها رو ببینی؛ این دستور چیزی منتشر نمی‌کنه.

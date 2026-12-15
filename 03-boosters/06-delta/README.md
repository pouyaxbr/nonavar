# تغییرات Git رو راحت‌تر ببین

[برگشت به بوسترها](../README.md) | [خانه نو نوار](../../README.md)

سطرهای حذف‌شده و اضافه‌شده رنگ جدا دارن؛ دستور هم همون git diff می‌مونه.

## نصب تکی

از پوشه اصلی ریپو:

```bash
./03-boosters/install plan delta
./03-boosters/install setup delta
```

## امتحانش کن

```zsh
delta --version
git -c pager.diff=delta diff
```

> نو نوار تنظیم Git رو تغییر نمی‌ده. اگر تستش رو پسندیدی، اول `git config --global --get pager.diff` رو چک کن، بعد در صورت تمایل `git config --global pager.diff delta` بزن. برای برگشت مقدار قبلی رو برگردون؛ اگر خالی بود با `git config --global --unset pager.diff` پاکش کن.

[فهرست بسته همین ابزار](Brewfile)

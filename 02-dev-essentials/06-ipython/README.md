# ۰۶ - IPython

[برگشت به الزامات توسعه](../README.md)

IPython یه پوسته تعاملی برای پایتونه. اگه فقط می‌خوای یه تکه کد رو سریع امتحان کنی، لازم نیست اول یه فایل بسازی.

## نصب تکی

از پوشه اصلی نو نوار:

```bash
./02-dev-essentials/install plan ipython
./02-dev-essentials/install install ipython
ipython --version
```

[فهرست نصب همین ابزار](Brewfile). بعد `ipython` رو بزن و مثلاً داخلش بنویس:

```python
sum([10, 14])
```

برای خروج `exit` رو بزن. بسته‌های نصب‌شده داخل محیط مجازی پروژه لزوماً توی IPython سراسری Homebrew در دسترس نیستن؛ اگه برای همون پروژه لازمش داری، IPython رو داخل محیط خود پروژه نصب و اجرا کن.

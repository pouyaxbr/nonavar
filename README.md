# نو نوار

![نو نوار؛ کیت ویژه ترمینال برای افزایش بهره‌وری و سرعت](assets/nonavar-cover.png)

نو نوار ترمینال رو از جایی که فقط توش دستور می‌زنی، به میز کارت تبدیل می‌کنه. همه چی دم دسته، خوندن و ویرایش کردن راحته و فاصله گشت‌وگذار تا پیدا کردن کمه...

<p align="center"><em>A fresh look for your terminal. Fewer keystrokes, more done.</em></p>

<p align="center" dir="rtl">
  <a href="#start"><kbd>⚡ شروع سریع</kbd></a> &nbsp;
  <a href="#stations"><kbd>🧭 ایستگاه‌ها</kbd></a> &nbsp;
  <a href="https://github.com/pouyaxbr/nonavar/releases"><kbd>✦ تازه‌های نسخه</kbd></a>
</p>

## کار همون کاره، راهش کوتاه‌تره

اول فایل مارک‌داون تسک رو می‌خونیم، بعد سورس رو پیدا می‌کنیم، تغییرش می‌دیم و با `git diff` نتیجه رو می‌بینیم. توی نو نوار، همه‌چیز توی همون ترمینال می‌مونه.

<blockquote dir="rtl">
<details dir="rtl">
<summary dir="rtl" align="right"><img src="assets/terminal-before.svg" width="18" height="17" align="middle" alt=""> <kbd>قبل</kbd> <strong>ترمینال معمولی</strong></summary>
<img src="assets/nonavar-before.gif" alt="همون تسک در ترمینال معمولی">
</details>
<details dir="rtl">
<summary dir="rtl" align="right"><img src="assets/terminal-after.svg" width="18" height="17" align="middle" alt=""> <kbd>بعد</kbd> <strong>ترمینال نو نوار</strong></summary>
<img src="assets/nonavar-after.gif" alt="همون تسک با نو نوار">
</details>
</blockquote>

<a name="stations"></a>

## 🧭 از کجا شروع کنم؟

| ایستگاه | اینجا چی داریم؟ | راهنما |
| :--- | :--- | :--- |
| **۰۱ - پایه ترمینال** | Homebrew، Ghostty، فونت، پوسته Zsh و خط فرمان Starship | [راهنمای پایه](01-base/README.md) |
| **۰۲ - الزامات توسعه** | Git و GitHub CLI، Node.js و npm و pnpm، Python و IPython، Docker | [راهنمای الزامات توسعه](02-dev-essentials/README.md) |
| **۰۳ - بوسترها** | سریع‌تر پوشه عوض کن، توی پروژه بگرد، تاریخچه و تغییرات Git رو راحت‌تر بخون | [راهنمای بوسترها](03-boosters/README.md) |
| **۰۴ - ابزارها** | ابزارهایی که خودمون می‌سازیم و نگه می‌داریم. | [همه ابزارها](04-tools/README.md) |


<a name="start"></a>

## ⚡ یه شروع تمیز و راحت

<p dir="rtl" align="right">این باکس رو کپی کن و توی ترمینال بزن.</p>

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

<p dir="rtl" align="right">نصب کامل به‌ترتیب از چهار ایستگاه می‌گذره. پیش نیاز‌های لازمه رو خودش بررسی و در صورت لزوم نصب می‌کنه. برای نصب تکی یا نصب یک ایستگاه، از جدول بالا برو سراغ همون راهنما.</p>

<blockquote dir="rtl">
<p dir="rtl" align="right">بعد از انتشار اولین نسخه، برای خبر گرفتن از نسخه‌های تازه، از بالای ریپو این مسیر رو برو:</p>
<p dir="ltr" align="right"><kbd>Watch</kbd> → <kbd>Custom</kbd> → <kbd>Releases</kbd></p>
</blockquote>

<p dir="ltr" align="right">
  <a href="https://github.com/pouyaxbr/nonavar/stargazers"><img src="https://img.shields.io/badge/GitHub-Star-6B4EAE?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="GitHub Star"></a>
  &nbsp;
  <a href="https://github.com/pouyaxbr/nonavar/watchers"><img src="https://img.shields.io/badge/GitHub-Watch-147669?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="GitHub Watch"></a>
</p>

---

> ✦ ساخته شده توسط [پویا بهرامی](https://github.com/pouyaxbr)

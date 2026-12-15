# نو نوار

![نو نوار؛ کیت ویژه ترمینال برای افزایش بهره‌وری و سرعت](99-assets/nonavar-cover.png)

نو نوار ترمینال رو از جایی که فقط توش دستور می‌زنی، به میز کارت تبدیل می‌کنه. همه چی دم دسته، خوندن و ویرایش کردن راحته و فاصله گشت‌وگذار تا پیدا کردن کمه...

~~~text
A fresh look for your terminal. Fewer keystrokes, more done.
~~~

## کار همون کاره، راهش کوتاه‌تره

اول فایل مارک‌داون تسک رو می‌خونیم، بعد سورس رو پیدا می‌کنیم، تغییرش می‌دیم و با `git diff` نتیجه رو می‌بینیم. توی نو نوار، همه‌چیز توی همون ترمینال می‌مونه.

<blockquote dir="rtl">
<details dir="rtl">
<summary dir="rtl" align="right"><img src="99-assets/terminal-before.svg" width="18" height="17" align="middle" alt=""> <kbd>قبل</kbd> <strong>ترمینال معمولی</strong></summary>
<img src="99-assets/nonavar-before.gif" alt="همون تسک در ترمینال معمولی">
</details>
<details dir="rtl">
<summary dir="rtl" align="right"><img src="99-assets/terminal-after.svg" width="18" height="17" align="middle" alt=""> <kbd>بعد</kbd> <strong>ترمینال نو نوار</strong></summary>
<img src="99-assets/nonavar-after.gif" alt="همون تسک با نو نوار">
</details>
</blockquote>

## 🧭 از کجا شروع کنم؟

| ایستگاه | اینجا چی داریم؟ | راهنما |
| :--- | :--- | :--- |
| **۰۱ - پایه ترمینال** | Homebrew، Ghostty، فونت، پوسته Zsh و خط فرمان Starship | [راهنمای پایه](01-base/README.md) |
| **۰۲ - الزامات توسعه** | Git و GitHub CLI، Node.js و npm و pnpm، Python و IPython، Docker | [راهنمای الزامات توسعه](02-dev-essentials/README.md) |
| **۰۳ - بوسترها** | سریع‌تر پوشه عوض کن، توی پروژه بگرد، تاریخچه و تغییرات Git رو راحت‌تر بخون | [راهنمای بوسترها](03-boosters/README.md) |
| **۰۴ - ابزارها** | ابزارهایی که خودمون می‌سازیم و نگه می‌داریم. | [همه ابزارها](04-tools/README.md) |


## ⚡ یه شروع تمیز و راحت

<p dir="rtl" align="right">این باکس رو کپی کن و توی ترمینال بزن.</p>

```bash
installer=$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/pouyaxbr/nonavar/main/bootstrap.sh) && /bin/bash -c "$installer"
```

---

> ✦ ساخته شده توسط [پویا بهرامی](https://github.com/pouyaxbr)

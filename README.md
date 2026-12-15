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


## ⚡ یه شروع تمیز

<p dir="rtl" align="right"><strong>۱. اول Homebrew رو آماده کن.</strong> روی مک تازه، دستور رسمی رو از <a href="01-base/01-homebrew/README.md">راهنمای Homebrew</a> بزن.</p>

<p dir="rtl" align="right"><strong>۲. نو نوار رو بگیر.</strong> با Git و حسابی که به ریپوی خصوصی دسترسی داره، توی Terminal بزن:</p>

```bash
git clone https://github.com/pouyaxbr/nonavar.git
cd nonavar
```

اگه Git نصب نیست، `brew install git` رو بزن. برای روش ورود به ریپوی خصوصی، [راهنمای GitHub](https://docs.github.com/en/get-started/git-basics/about-remote-repositories) رو ببین. اگه از قبل ریپو رو داری، به‌جای کلون دوباره همون پوشه رو باز کن و `git pull --ff-only` بزن.

<p dir="rtl" align="right"><strong>۳. نصب کن و راهش بنداز.</strong></p>

```bash
./install.sh start
```

این دستور چهار ایستگاه رو به‌ترتیب جلو می‌بره و تنظیمات Ghostty و Zsh رو با بک‌آپ وصل می‌کنه. بعد یه تب تازه باز کن؛ اگه Ghostty باز بوده، کامل ببند و دوباره بازش کن.

> Docker جدا نصب می‌شه و بسته نصب «خط» هنوز توی ریپو نیست. [پیش‌فرض‌کردن Ghostty و Quick Terminal](01-base/02-ghostty/README.md) از تنظیمات مک و خود برنامه انجام می‌شن.

## 📌 قبل از نصب

- داریم برای **مک‌های Apple Silicon** جلو می‌ریم. خط رو با Ghostty تست کردیم؛ بسته نصب خط داخل این ریپو نیست و نصب کامل نو نوار روی یه مک تازه هنوز تست نشده.
- **از پایه شروع کن.** برای امتحان ظاهر و میان‌برهای ترمینال لازم نیست ابزارهای توسعه یا Docker رو از همون اول راه بندازی. [راهنمای پایه ترمینال](01-base/README.md)

---

> ✦ ساخته شده توسط [پویا بهرامی](https://github.com/pouyaxbr)

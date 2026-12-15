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

<p dir="rtl" align="right">روی مک Apple Silicon، کل این باکس رو کپی کن، توی Terminal بچسبون و Enter بزن. برای شروع لازم نیست Git نصب کنی یا چیزی کلون کنی.</p>

```bash
/bin/bash <<'NONAVAR'
set -e
if [ "$(uname -s)/$(uname -m)" != Darwin/arm64 ]; then
  echo 'Open this in Terminal on an Apple Silicon Mac.' >&2; exit 1
fi
dest="$HOME/Documents/nonavar"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  echo "Already exists; nothing changed: $dest" >&2; exit 1
fi
if [ ! -x /opt/homebrew/bin/brew ]; then
  installer="$(/usr/bin/curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  /bin/bash -c "$installer" </dev/tty
fi
brew_env="$(/opt/homebrew/bin/brew shellenv)"
eval "$brew_env"
command -v gh >/dev/null 2>&1 || /opt/homebrew/bin/brew install gh </dev/tty
gh auth status --hostname github.com >/dev/null 2>&1 || gh auth login --hostname github.com --web --git-protocol https </dev/tty
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
gh api --hostname github.com repos/pouyaxbr/nonavar/tarball/main > "$work/nonavar.tar.gz"
mkdir "$work/source"
/usr/bin/tar -xzf "$work/nonavar.tar.gz" --strip-components=1 -C "$work/source"
test -x "$work/source/install.sh"
mkdir -p "$HOME/Documents"
if [ -e "$dest" ] || [ -L "$dest" ]; then exit 1; fi
mv "$work/source" "$dest"
cd "$dest"
status=0
./install.sh start </dev/tty || status=$?
if [ "$status" -eq 3 ]; then
  echo 'NoNavar is set up. Khat still needs its separate package.'
else
  exit "$status"
fi
NONAVAR
```

اگه [Homebrew](https://brew.sh/) نصب نباشه، نصب‌کننده رسمی باز می‌شه و وسط کار ممکنه تأیید بخواد. چون ریپو فعلاً خصوصیه، اگه از قبل وارد نشده باشی، [ورود به GitHub](https://cli.github.com/manual/gh_auth_login) توی مرورگر باز می‌شه؛ با حسابی وارد شو که به نو نوار دسترسی داره.

بعد از نصب یه تب تازه باز کن. پوشه موجود `~/Documents/nonavar` دست نمی‌خوره. اگه دانلود تموم شد ولی مرحله نصب قطع شد، از داخل همون پوشه `./install.sh start` رو دوباره بزن. Docker جداست و بسته نصب «خط» هنوز توی ریپو نیست.

## 📌 قبل از نصب

- داریم برای **مک‌های Apple Silicon** جلو می‌ریم. خط رو با Ghostty تست کردیم؛ بسته نصب خط داخل این ریپو نیست و نصب کامل نو نوار روی یه مک تازه هنوز تست نشده.
- **از پایه شروع کن.** برای امتحان ظاهر و میان‌برهای ترمینال لازم نیست ابزارهای توسعه یا Docker رو از همون اول راه بندازی. [راهنمای پایه ترمینال](01-base/README.md)

---

> ✦ ساخته شده توسط [پویا بهرامی](https://github.com/pouyaxbr)

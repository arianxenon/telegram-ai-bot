# 🤖 ربات هوش مصنوعی تلگرام (OpenRouter)

یک ربات تلگرام که مثل یک چت‌بات هوش مصنوعی کار می‌کند و به **OpenRouter API**
وصل است. حافظه‌ی گفتگو دارد، چند مدل را پشتیبانی می‌کند و آماده‌ی اجرای رایگان
روی هاست است — **بدون نیاز به روشن ماندن کامپیوتر**.

## ✨ امکانات

- چت آزاد با هوش مصنوعی (فارسی / انگلیسی)
- حافظه‌ی گفتگو برای هر کاربر (`MAX_HISTORY`)
- `/reset` برای شروع تازه
- `/model` برای دیدن مدل فعلی
- خطاهای واضح (کلید نامعتبر، محدودیت نرخ، مدل پیدا نشد)
- سازگار با **هر** مدل OpenRouter (رایگان یا پولی)
- آماده‌ی دیپلوی روی Render / Koyeb / Fly / Railway / VPS

## 📁 ساختار

| فایل | نقش |
|---|---|
| `bot.py` | هندلرهای تلگرام + health server |
| `ai.py` | ارتباط با OpenRouter |
| `memory.py` | حافظه‌ی گفتگو (in-memory) |
| `config.py` | خواندن تنظیمات از محیط |
| `Dockerfile` | ساخت ایمیج برای هاست |
| `render.yaml` | تعریف سرویس روی Render |

---

## 🔑 ۱. گرفتن کلیدها

### توکن تلگرام
1. در تلگرام به [@BotFather](https://t.me/BotFather) پیام بده
2. `/newbot` → نام و یوزرنیم (ختم به `bot`)
3. توکن را کپی کن

### کلید OpenRouter
1. برو به [openrouter.ai](https://openrouter.ai) و ثبت‌نام کن
2. صفحه‌ی [Keys](https://openrouter.ai/keys) → **Create Key**
3. کلید (شبیه `sk-or-v1-...`) را کپی کن
4. برای مدل رایگان: [مدل‌های رایگان](https://openrouter.ai/models?max_price=0)

> ⚠️ کلیدها را **هرگز** داخل کد یا GitHub نگذار.

---

## 💻 ۲. اجرای محلی (برای تست)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
notepad .env
```

داخل `.env`:

```
TELEGRAM_BOT_TOKEN=123456:ABC...
OPENROUTER_API_KEY=sk-or-v1-...
OPENROUTER_MODEL=meta-llama/llama-3.3-70b-instruct:free
```

اجرا:

```powershell
.\.venv\Scripts\python.exe bot.py
```

سپس در تلگرام `/start` بزن.

---

## ☁️ ۳. دیپلوی روی Render (رایگان)

### الف) آپلود به GitHub

```powershell
git init
git add .
git commit -m "Initial commit: Telegram AI bot"
```

یک ریپو خالی در GitHub بساز و:

```powershell
git remote add origin https://github.com/USERNAME/telegram-ai-bot.git
git branch -M main
git push -u origin main
```

### ب) ساخت سرویس در Render

1. برو به [render.com](https://render.com) و با GitHub ثبت‌نام کن
2. **New → Blueprint** (یا **New → Web Service** و ریپو را انتخاب کن)
3. Render فایل `render.yaml` را می‌خواند و سرویس را می‌سازد
4. در بخش **Environment** این‌ها را وارد کن:
   - `TELEGRAM_BOT_TOKEN`
   - `OPENROUTER_API_KEY`
   - `OPENROUTER_MODEL` (اختیاری)
5. **Deploy** را بزن

> `PORT` را Render خودش ست می‌کند؛ تو کاری نداری.

### ج) بیدار نگه داشتن (مهم)

سرویس رایگان Render بعد از ۱۵ دقیقه بی‌کاری می‌خوابد. با یک سرویس رایگان
مثل [cron-job.org](https://cron-job.org) هر ۱۰ دقیقه به آدرس سرویس درخواست بزن
تا بیدار بماند:

- URL: `https://YOUR-SERVICE.onrender.com/`
- Interval: هر ۱۰ دقیقه

---

## 🐳 ۴. دیپلوی با Docker (هر جا)

```powershell
docker build -t telegram-ai-bot .
docker run -d --env-file .env --name ai-bot telegram-ai-bot
```

روی سرور/VPS همین کافی است. `PORT` را اگر پلتفرم لازم دارد ست کن.

---

## ⚙️ تنظیمات (متغیرهای محیطی)

| متغیر | پیش‌فرض | توضیح |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | — | اجباری |
| `OPENROUTER_API_KEY` | — | اجباری |
| `OPENROUTER_MODEL` | `...:free` | نام مدل |
| `MAX_TOKENS` | `1024` | حداکثر طول پاسخ |
| `MAX_HISTORY` | `20` | تعداد پیام‌های حافظه |
| `SYSTEM_PROMPT` | دستیار فارسی | شخصیت ربات |
| `PORT` | خالی | روی هاست خودکار ست می‌شود |

---

## 🧠 چه چیزی یاد می‌گیری

- کار با **API** و احراز هویت با Bearer Token
- ساختاردهی پروژه به ماژول
- مدیریت **حافظه‌ی گفتگو**
- مدیریت خطا و پیام‌های کاربرپسند
- **Docker** و دیپلوی ابری
- نگه‌داشتن secret در محیط، نه در کد

## 🛠 عیب‌یابی

### خطای `ConnectTimeout` / `TimedOut` هنگام اتصال به تلگرام
در برخی شبکه‌ها (مثلاً ایران) دسترسی مستقیم به `api.telegram.org` و
`openrouter.ai` بسته است. یک کلاینت پروکسی (v2rayN / Clash / ...) روشن کن و
در `.env` بنویس:

```
PROXY_URL=socks5://127.0.0.1:10808
```

- پورت را از تنظیمات کلاینت بگیر (v2rayN معمولاً SOCKS روی `10808` و HTTP روی `10809`).
- اگر کلاینتت HTTP است: `PROXY_URL=http://127.0.0.1:7890`
- تایم‌اوت‌ها در `bot.py` روی ۳۰ ثانیه تنظیم شده‌اند تا پروکسی کند مشکلی نسازد.
- روی هاست خارج از ایران (مثل Render) `PROXY_URL` را **خالی** بگذار.

### خطای `404` مدل پیدا نشد
نام مدل باید دقیقاً مطابق لیست OpenRouter باشد. مدل‌های رایگان را اینجا ببین:
<https://openrouter.ai/models?max_price=0>

### خطای `401` یا `402`
- `401` → کلید `OPENROUTER_API_KEY` اشتباه است.
- `402` → اعتبار کافی نیست؛ یک مدل `:free` انتخاب کن.

---

## 📄 مجوز

MIT

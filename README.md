# Quran & Hadith – Islamic Knowledge Portal

A responsive, multilingual (**Arabic RTL / English LTR / Hindi LTR**) Islamic knowledge web portal built with **Python (Flask)**, **Bootstrap 5**, and **Minimal White & Emerald** light/dark themes.

## Features Currently Live
- **Minimal White & Green Islamic Theme** with subtle geometric pattern and **Light / Dark mode** toggle
- **3 Languages**: English (`LTR`), Arabic (`RTL` with Bootstrap RTL), and Hindi (`LTR`)
- **Quran Section (`/quran/`)**: All **30 Paras (01–30)** in ascending order with quick search and a direct in-page Mushaf reader (no PDF viewer) for **Paras 01–15**
  - Drop `Chapter16.pdf` … `Chapter30.pdf` into the project root and run `python scripts/extract_paras.py` to add them automatically
- **About Us (`/about`)** & **Contact Us (`/contact`)**:
  - Direct WhatsApp link for **Simnan I. Vadaliwala** (`8511743200`)
  - CSRF-protected and validated contact form
- **Security**: Session-based CSRF verification, open-redirect protection, security headers, safe error pages (`403` / `404` / `500`), and no hardcoded secrets

## Local Setup (Windows 10)

```powershell
cd "C:\Users\simna\OneDrive\Desktop\Islamic Hadith"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Free Deployment on Render

1. Push this project folder to a public or private **GitHub** repository (ensure `.env` is NOT pushed — `.gitignore` already excludes it).
2. Create a free account at [render.com](https://render.com) and sign in with GitHub.
3. Click **New + → Web Service** (or **New + → Blueprint** to auto-read `render.yaml`).
4. Select your GitHub repository and configure:
   - **Runtime:** Python 3
   - **Instance Type:** Free
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
5. Add Environment Variables (auto-filled if using `render.yaml`):
   - `FLASK_ENV` = `production`
   - `SECRET_KEY` = click **Generate**
   - `SESSION_COOKIE_SECURE` = `true`
   - `CONTACT_NAME` = `Simnan I. Vadaliwala`
   - `CONTACT_PHONE_DISPLAY` = `8511743200`
   - `CONTACT_WHATSAPP_NUMBER` = `918511743200`
6. Click **Create Web Service**. Render will build and give you a live HTTPS link like `https://quran-hadith-portal.onrender.com`.

> Note: Render Free Web Services sleep after ~15 minutes of inactivity and wake up automatically on the next visit (first load takes ~30–50 seconds).

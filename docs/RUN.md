# Ishga tushirish (RUN)

## O'rnatish
```bash
cd backend
pip install -r requirements.txt
```
## DB
```bash
python scripts/seed.py
```
## Backend
```bash
cd backend
uvicorn main:app --reload --port 8000
```
## Frontend
```bash
cd frontend
npm install
npm run dev
```
## Dev mode (Telegram siz)
`.env` da `DEV_MODE=true`, frontend `.env` da `VITE_INIT_DATA=dev:12345:Ali`.

## Telegram
BotFather orqali Mini App URL ni sozlang, initData avtomatik yuboriladi.
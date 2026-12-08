# Texnik arxitektura (TECHNICAL_ARCHITECTURE)

## Stil
Modular monolith: FastAPI + PostgreSQL. Redis/mikroservislar yoʻq (MVP).

## Modullar
auth, users, regions, homes, inventory, economy, production, quests, referrals, social (visits), moderation, localization.

## Frontend
Telegram Mini App (React + Vite). Three.js faqat onboarding sahnasida, keyin dispose. 2D fallback.

## Backend authoritative
Barcha balans, mukofot, ishlab chiqarish, referral status serverda.

## Auth
Telegram initData HMAC-SHA256 validatsiya (bot token bilan). Dev mode: fake user (faqat dev env).

## API
REST JSON. Rate limiting in-memory + DB. Idempotency keys.
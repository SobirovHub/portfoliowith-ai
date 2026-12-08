# Xavfsizlik va maxfiylik (SECURITY_AND_PRIVACY)

- Telegram initData serverda HMAC-SHA256 orqali validatsiya.
- Backend authoritative; frontend qiymatlariga ishonilmaydi.
- Minimal shaxsiy maʼlumot: faqat Telegram display name (opt-out).
- Shaxsiy chat yoʻq.
- Rate limiting, idempotency keys, audit log.
- Referral: self-referral va ring oldini olish, delayed unlock.
- Bloklash/shikoyat.
- Maxfiy kalitlar .env da, .env.example taqdim etiladi.
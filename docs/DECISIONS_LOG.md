# Qarorlar jurnali (DECISIONS_LOG)

Avtomatik rejimda tanlangan qarorlar. Har biri: savol, tanlangan variant, sabab, keyinroq qanday oʻzgartirish.

## D1. Apostrof shakli
- Savol: oʻ/gʻ uchun qaysi belgi?
- Tanlangan: U+02BB (ʻ) — oʻ, gʻ, maʼlumot.
- Sabab: rasmiy oʻzbek lotin imlosiga mos, keng tarqalgan.
- Oʻzgartirish: GLOSSARY va lokalizatsiya fayllarida global replace.

## D2. Ishchi nom
- Savol: "Oʻzbekiston Virtual Dunyosi" yakuniy nommi?
- Tanlangan: Ishchi nom sifatida saqlandi, yakuniy nom keyinroq.
- Sabab: foydalanuvchi "not final" deb belgilagan.
- Oʻzgartirish: config va i18n orqali.

## D3. Viloyat chegaralari manbasi
- Savol: qaysi geomaʼlumot manbasi?
- Tanlangan: UNVERIFIED — manba tasdiqlanmaguncha soddalashtirilgan sxematik 14 viloyat shakli (qoʻlda chizilgan, haqiqiy chegaralarni daʼvo qilmaydi).
- Sabab: litsenziya tekshirilmagan; haqiqiy chegaralarni ixtiro qilmaslik.
- Oʻzgartirish: tasdiqlangan GeoJSON bilan almashtirish.

## D4. Uy tierlari soni
- Tanlangan: 3 tier (boshlangʻich, oʻrta, boy).
- Sabab: MVP uchun yetarli vizual farq.

## D5. Referral mukofot chegaralari
- Tanlangan: inviter/invitee har biri Coin 50, Wood 10, Food 10; milestone: onboarding tugashi, birinchi uy qurilishi, birinchi kunlik kvest. Kunlik cap 5, umumiy cap 50.
- Sabab: kichik, cheklangan, power advantage bermaydi.

## D6. Minor yosh chegarasi
- Tanlangan: Telegram foydalanuvchisi 13+ (platforma qoidalariga mos). 13 dan kichiklar uchun ota-ona roziligi — UNVERIFIED (yuridik maslahat kerak).
- Sabab: minimal maʼlumot, shaxsiy chat yoʻq.

## D7. Jamoa hajmi
- Tanlangan: yakka dasturchi, 8–12 hafta.

## D8. Redis/mikroservislar
- Tanlangan: MVPda yoʻq. Rate limit in-memory + DB. Keyinroq Redis.

## D9. 3D xarita
- Tanlangan: Three.js faqat onboarding, dispose; WebGL yoʻq boʻlsa 2D fallback.

## D10. Backend
- Tanlangan: FastAPI + PostgreSQL modular monolith.
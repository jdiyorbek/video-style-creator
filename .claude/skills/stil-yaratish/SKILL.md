---
name: stil-yaratish
description: Yangi video stil (uslub) yasaydigan skill. Namuna video yoki foydalanuvçining tasviri asosida Hook, Body va CTA qismlariga bölingan, qiymatlari ölçab olingan stil skill'ini (.claude/skills/<stil>/SKILL.md) yozadi. "Yangi stil yasa", "şu videoni stil qil", "stilni analiz qil" deyilganda işlat.
---

# Stil yaratiş

Bu skill **stilning özi emas**. U stil yasaydigan zavod. Natijasi: `.claude/skills/<stil-nomi>/` papkasi, unda stil skill'i, reference kadrlar va (kerak bölsa) render sozlamalari böladi.

Birinçi tayyor stil namunasi: `.claude/skills/mars/`.

---

## Asosiy tamoyillar

1. **Ölçangan qiymat, töqilgan qiymat emas.** Har rang, şrift kattaligi va animatsiya vaqti namunadan olinadi: rang pipetka bilan, vaqt kadrlar soni bilan, joy pikselda. Namunada yöq narsa yozilmaydi. Aniq bölmasa `⚠ taxmin` belgisi qöyiladi va sababi yoziladi.
2. **Video 3 qismdan iborat: Hook → Body → CTA.** Stil har qismda nima bölişini alohida aytadi. Umumiy qoidalar (rang, şrift, ötişlar) bir marta yoziladi, qismlar ularga havola qiladi.
3. **Qayta işlatsa böladigan qilib yoz.** Stil faqat bitta videoni tasvirlamaydi. U boşqa mavzudagi videoga ham qöllanadigan qoidalar töplami. Namuna xronologiyasi faqat misol sifatida qöşiladi.
4. **Har qiymat 1080×1920 (9:16) ga keltiriladi.** Namuna boşqa ölçamda bölsa, qiymatlar qayta hisoblanadi va manba ölçami yoziladi.
5. **Vaqt soniya va kadrda yoziladi.** Masalan `0.23 s (7 kadr @30)`.
6. **Til:** stil fayli özbekça, yangi lotin alifbosida (ö, ğ, ş, ç).

---

## Ish jarayoni

### 1-qadam. Kirişni aniqla
Boşlaşdan oldin bilib ol (foydalanuvçi aytmagan bölsa, söra):
- **Stil nomi.** Papka nomi kiçik harf va lotinça böladi: `mars`, `venera`.
- **Manba:** namuna video(lar), foydalanuvçining sözlari yoki ikkalasi.
- **Video turi:** informatsion Reels (organik) yoki reklama (target). Bu CTA'ni tübdan özgartiradi.
- **Brend:** logo, brend ranglari, şrift bormi.

### 2-qadam. Namunani analiz qil
Asboblar: `ffprobe`, `ffmpeg`, Python (PIL/numpy). Videoni `-I` bilan işlat, faylni alohida papkaga qöy.

1. **Pasport:** ölçam, fps, davomiylik, audio bor-yöqligi.
2. **Kesişlar:** sahna özgarişini top (`ffmpeg -vf "select='gt(scene,0.3)',showinfo"`) va har kesiş vaqtini yoz.
3. **Kontakt varaqlar:** har 0.5 s da 1 kadr, 6×4 tile. Umumiy rasmni şulardan ol.
4. **Har effekt uçun kadrma-kadr lenta:** matn kirişi, ketişi, ötiş, counter, beyj. Kirişning boşi va oxirini top, kadrlarni sana.
5. **Ranglar:** pipetka bilan HEX ol. Matn, ta'kid, fon, gradientning ikki uçi. Siqilgan videoda rang ozgina siljiydi, şuning uçun bir neçta kadrdan örtaçasini ol.
6. **Şrift:** harf şakllarini körib ayt (g, y, a, R, raqamlar). Nomi aniq bölmasa ⚠ va 2–3 muqobil yoz.
7. **Joylaşuv:** matn bloki, raqam va beyjning markazi va kengligi, kadr % va px@1080 da.
8. **Ovoz:** SFX qayerda (whoosh, click, pop), musiqa, ovoz balandligi. Quloq bilan tekşiriş kerak bölsa ⚠ qöy.
9. **Matn mazmuni:** nutqni transkripsiya qil (Whisper) va qaysi söz ekranga çiqqanini, qaysisi çiqmaganini taqqosla. Stil "nimani yozadi"ni ham belgilaydi.

### 3-qadam. Hook / Body / CTA çegarasini belgila
Namunada har qism qaysi soniyadan qaysi soniyagaça davom etişini top. Ötiş (perexod) qaysi kadrda va qanaqa ekanini yoz.

### 4-qadam. Stil faylini yoz
`shablon.md` ni nusxa ol va `.claude/skills/<stil>/SKILL.md` ga töldir. Bölimlarning tartibi va nomlari özgarmaydi, şunda stillarni bir-biri bilan taqqoslaş oson böladi. Namunada bölim umuman yöq bölsa, "Bu stilda işlatilmaydi" deb yoz, böş qoldirma.

### 5-qadam. Reference kadrlarni saqla
`.claude/skills/<stil>/reference/` papkasiga sayla: umumiy varaqlar va har effekt uçun lenta. Nomlari bölim nomiga mos bölsin (`hook_01.jpg`, `cta_tugma.jpg`, `otish_piksel.jpg`). Har rasm 1 MB dan kiçik bölsin.

### 6-qadam. Sinov render
Mumkin bölsa stilni boşqa footage'ga qöllab 5–10 soniyalik sinov qil (`.claude/skills/mars/engine/mars_render.py` ni asos qilib ol). Namuna bilan yonma-yon taqqosla. Farq çiqsa, qiymatni tuzat. Sinovdan ötmagan qiymatga ⚠ qöy.

### 7-qadam. Yakunla
- `.claude/skills/README.md` dagi stillar röyxatiga qöş.
- `MEMORY.md` dagi "Stillar" bölimiga bir qator yoz, aniq bölmagan narsalarni "Qiliş kerak" ga qöş.
- Commit va push qil.
- Foydalanuvçiga stilning 3–4 asosiy belgisini va ⚠ belgili hamma narsani ayt.

---

## Har qismda nimaga qaraş kerak

### Hook (0 – ~3 s)
Hook'ning vazifasi: birinçi 1–2 soniyada scroll'ni töxtatiş.
- **Hook turi:** katta sarlavha, tablo/plaşka, raqam, savol, logo, vizual zarba (zoom, çaqnaş) yoki ularning birikmasi. Stil bir neçta hook variantini berişi mumkin, har biri alohida yoziladi.
- **Birinçi kadr:** matn 0-kadrdanoq turadimi yoki keyin çiqadimi? Muqova (cover) sifatida ham işlaydimi?
- **Hook matni:** necha söz, qaysi şrift va kattalik, qayerda.
- **Hook'dan Body'ga ötiş:** turi, davomiyligi, ovozi.

### Body
- **Subtitr matni:** qaysi sözlar çiqadi (har söz emas, kalit iboralar), necha qator, kiriş va ketiş.
- **Raqamlar:** counter, gradient, izoh, qaysi paytda çiqadi (raqam aytilgan söz bilan bir kadrda yoki oldinroq).
- **Ta'kid:** kalit söz rangi, plaşka, beyj, röyxat (1, 2, 3).
- **Motion grafika:** full screen grafika, ikonka, örq, B-roll, ekran yozuvi. Qaçon gapiruvçidan grafikaga ötiladi.
- **Footage işlovi:** kesiş ritmi, punch-in zoom, rang korreksiyasi.
- **Ritm:** blok necha soniya turadi, bloklar orasida pauza bormi.

### CTA (oxirgi ~3–5 s)
Video turiga qarab ikki variant yoziladi:
- **Organik Reels:** obuna böling, komment qoldiring, saqlab qöying, dösingizga yuboring. Ikonkalar (yurak, komment, saqlaş) animatsiyasi bormi?
- **Reklama (target):** "Pastdagi tugmani bosing", "Batafsil", "Röyxatdan öting". Instagram'ning öz tugmasi pastda turadi, şuning uçun strelka yoki körsatkiç ana şu joyga qarab harakatlaniş kerak.
- **CTA animatsiyasi:** pulsatsiya, strelka, tugma şakli, logo, oxirgi kadr qançaga turadi.

### Umumiy (hamma qism uçun)
Ranglar, şriftlar, animatsiya tezlik darajalari, ötişlar, ovoz, "qilma" röyxati. Bular bir marta yoziladi.

---

## Xavfsiz zonalar (9:16, 1080×1920)
Instagram interfeysi kadrning bir qismini yopadi. Muhim matn va grafika şu çegaralardan içkarida tursin:
- tepa ≈ 220 px (profil nomi, "Reels" yozuvi);
- past ≈ 380 px (izoh, musiqa, reklamada tugma);
- öng ≈ 140 px (like, komment, ulaşiş ikonkalari).

⚠ Bu qiymatlar taxminiy, interfeys yangilansa özgaradi. Har stil faylida tekşirilgan qiymatni yoz.

---

## Sifat tekşiruvi (yakunlaşdan oldin)
- [ ] Har bölim töldirilgan yoki "işlatilmaydi" deb yozilgan.
- [ ] Har rang HEX, har vaqt s va kadr, har ölçam px@1080 da yozilgan.
- [ ] Taxminiy qiymatlarga ⚠ qöyilgan va foydalanuvçiga aytilgan.
- [ ] Hook, Body va CTA çegaralari namuna xronologiyasida körsatilgan.
- [ ] CTA ikki variantda yozilgan (organik va reklama) yoki nega bittasi ekani aytilgan.
- [ ] "Qilma" röyxatida kamida 5 ta band bor.
- [ ] Reference kadrlar saqlangan va SKILL.md da tilga olingan.

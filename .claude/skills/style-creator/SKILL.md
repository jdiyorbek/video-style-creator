---
name: style-creator
description: Style Creator. Yangi video stil (uslub) yasaydigan skill. Namuna video yoki foydalanuvçining tasviri asosida dizayner darajasidagi, brendga boğlanmagan stil yozadi: ranglar, şriftlar, animatsiya, Hook, Body va CTA qoidalari. "Yangi stil yasa", "şu videoni stil qil", "stilni analiz qil" deyilganda işlat.
---

# Style Creator

Bu skill stilning özi emas, stil yasaydigan zavod. Natija: `.claude/skills/<stil-nomi>/` papkasi. Unda `SKILL.md` (`shablon.md` böyiça), `reference/` kadrlar va kerak bölsa render sozlamalari turadi.

Eski namuna stil (arxivda): `arxiv/mars/`. Render dvigateli: `arxiv/mars/engine/mars_render.py`.

---

## 1. Stil nima va nima emas

**Stil** bu video qanday körinişi va harakatlanişining qoidalar töplami. U istalgan mavzu va istalgan mijozga qöllanadi.

**Stil brendga boğlanmaydi.** Logo, kompaniya nomi va brend ranglari stilning bir qismi emas. Stil ular uçun **slot** qoldiradi:
- `ta'kid rangi` slot'i: brend rangi berilsa, şu rang almaştiriladi. Berilmasa, stilning öz rangi qoladi.
- `şrift` slot'i: brendning şrifti bölsa, qaysi rolga tuşişi aytiladi.
- `logo` slot'i: logo qöyilsa, qaysi joyda, qança ölçamda va qaysi qismda çiqişi aytiladi. Logoning özi stilga kirmaydi.

Stil 3 qatlamdan iborat, xuddi dizayn tizimidagidek:
1. **Tokenlar:** ranglar, şriftlar, ölçamlar, tezliklar. Bular raqamlar.
2. **Komponentlar:** matn turlari, beyj, plaşka, counter, strelka. Har biri tokenlardan yiğiladi.
3. **Qismlar:** Hook, Body va CTA. Ularda qaysi komponent qaçon va qayerda çiqişi belgilanadi.

---

## 2. Dizayn qoidalari (har stil şularga bösinadi)

Quyidagi raqamlar umumiy dizayn amaliyotidan olingan boşlanğiç qiymatlar. Stil ulardan çetga çiqsa, sababini yozadi.

### 2.1. Şriftlar: köpi bilan 2 oila
- **Display şrift:** Hook, sarlavha, raqam va qisqa qalin iboralar uçun.
- **Matn şrifti:** subtitr, izoh va uzun gaplar uçun.
- Ikkalasi bitta oila bölişi mumkin (masalan, Bold va Regular). Bu eng xavfsiz variant.
- **Qalinliklar:** jami köpi bilan 3 ta (masalan, Bold, Medium, Regular).
- **Özbek harflari:** şrift ö, ğ, ş, ç, ʻ (U+02BB) va ' belgilarini qöllaşi şart. Tekşiriş: hamma harfni bitta kadrda render qilib kör. Belgi yöq bölsa, almaştiriş qoidasini yoz.
- Subtitrda script, qöl yozuvi va dekorativ şriftlar işlatilmaydi, ular tez harakatda öqilmaydi.
- **Şrift ölçami @1080 kenglikda:** subtitr ≈ 56–80 px, sarlavha va Hook ≈ 90–140 px, raqam ≈ 140–260 px. Telefon ekranida tekşir.

### 2.2. Ranglar: 3 rol, 60-30-10
- **Neytral (≈60%):** asosan footage va oq yoki qora matn.
- **Asosiy rang (≈30%):** plaşka, fon va katta grafika.
- **Ta'kid (≈10%):** kalit söz, raqam, CTA. Bitta rang bölsin.
- Jami oq va qoradan taşqari **3 tagaça rang**. Gradient bitta rang deb hisoblanadi, agar uning ikki uçi bir oiladan bölsa.
- **Kontrast:** oddiy matn uçun kamida 4.5:1, katta matn uçun kamida 3:1. Footage ustidagi matn har kadrda öqilişi kerak. Öqilmasa, stil yeçimni aytadi: soya, plaşka yoki fonni qoraytiriş.
- Ranglarni telefonda tekşir: monitorda farqli körinadigan rang telefonda qoşilib ketişi mumkin.
- Har rang HEX'da va rolida yoziladi: "qayerda işlatiladi" va "qayerda işlatilmaydi".

### 2.3. Matn va öqiş tezligi
- Ekranda bir vaqtda **bitta matn bloki** turadi.
- Blokda **1–2 qator** böladi, qatorda 1–4 söz. Hook matni köpi bilan 6–7 söz.
- **Öqiş tezligi:** taxminan 15–20 belgi/s yoki 3 söz/s. Qisqa qator ham kamida 1–1.5 s turadi.
- Matnning "öqilişi" u **töliq çiqib bölgan** paytdan sanaladi, animatsiya boşlangan paytdan emas.
- Subtitr har sözni emas, **kalit iboralarni** körsatadi. Qaysi sözlar ekranga çiqişini stil aytadi.

### 2.4. Animatsiya
- **3 ta tezlik darajasi**, s va kadr @30 da:
  - tez ≈ 0.10–0.20 s (3–6 kadr): kiçik element, çaqnaş;
  - örta ≈ 0.20–0.40 s (6–12 kadr): matn kirişi, beyj;
  - sekin ≈ 0.50–1.20 s (15–36 kadr): counter, katta harakat, bounce.
- **Easing:** kirişda ease-out (tez boşlanib sekin töxtaydi), ketişda ease-in yoki qisqa fade. Linear harakat faqat ataylab qilingan bölsa.
- **Kiriş uslublari:** köpi bilan 3 ta asosiy, har birining qaçon işlatilişi yoziladi.
- **Ketiş:** kirişdan tezroq böladi (taxminan yarmi).
- **Turğan holat:** matn turganida harakatlanadimi (sekin zoom, siljiş, yöq).
- Har animatsiya hodisasiga ovoz bormi, aytiladi (2.7 ga qara).

### 2.5. Ötişlar
- **Köpi bilan 3 tur**, har biri uçun: davomiyligi, qaçon işlatilişi (Hook → Body, mavzu özgarişi, oddiy kesiş).
- Oddiy kesişlarning köpi ötişsiz (jump cut) böladi. Ötiş ma'no özgarganda qöyiladi.

### 2.6. Footage
- 9:16 crop qoidasi: yuz kadrning qaysi balandligida turadi, ikki kişi bölsa nima qilinadi.
- Punch-in zoom: qança (masalan, 1.15–1.25×) va qaçon.
- Rang korreksiyasi: kontrast, saturatsiya va "look".
- **Pattern interrupt:** taxminan har 2–4 s da ekranda nimadir özgaradi (kesiş, zoom, matn, grafika). ⚠ Bu tajriba qoidasi, ilmiy manba yöq.

### 2.7. Ovoz
- Musiqa: janri, tempi (BPM), nutq ostida qança past (masalan, −18…−24 dB).
- SFX: qaysi hodisaga qaysi tovuş (whoosh = ötiş, pop = beyj, click = typewriter, riser = Hook).
- Kesiş va animatsiyalar musiqa ritmiga tuşadimi.

### 2.8. Xavfsiz zonalar (1080×1920)
Instagram interfeysi kadrning çetlarini yopadi. Manbalardagi raqamlar har xil, şuning uçun ehtiyotkor qiymatlar:
- **Organik Reels:** tepa ≈ 220 px, past ≈ 350 px, yon tomonlar ≈ 120 px (öngdagi ikonkalar sababli).
- **Reklama (Meta tavsiyasi):** tepa 14% (≈ 270 px), past 35% (≈ 670 px), yon tomonlar 6% (≈ 65 px).
- Muhim matn va CTA şu zonadan içkarida böladi. Stil qaysi variantga mölçallanganini yozadi.

### 2.9. Simmetrik çetlar (foydalanuvçi qoidasi)
- Öngdan qança böş joy (margin, padding) qoldirilsa, **çapdan ham xuddi şunça** qoldiriladi. Kontent kenglik böyiça markazda turadi.
- Ikki tomondan qaysi biri kattaroq talab qilsa (masalan, öngdagi Instagram ikonkalari), **ikkala tomonga şu kattasi** qöyiladi.
- Bu kadr çetlariga ham, plaşka va beyj içidagi padding'ga ham tegişli: matndan plaşka çetigaça çap va öngda bir xil masofa.
- Ataylab assimetrik kompozitsiya qilinsa, stil buni alohida yozadi va sababini aytadi.

---

## 3. Hook / Body / CTA: har qismda nima belgilanadi

### HOOK (0 – ~3 s)
Vazifasi: birinçi 1–2 soniyada scroll'ni töxtatiş. Meta 3 soniyalik körişni sanaydi, şuning uçun Hook 3 s içida tugaydi.
- **Birinçi kadr:** 0-kadrdanoq matn va harakat böladi. Böş, qora yoki sekin boşlanadigan kadr bölmaydi. Kadr muqova (cover) sifatida ham işlaydi.
- **Hook variantlari** (stil 2–4 tasini tanlab, har birini dizayn qiladi):
  1. Katta sarlavha yoki savol;
  2. Raqam yoki natija ("500 coin", "3 kunda");
  3. Tablo yoki plaşka (e'lon, yangilik);
  4. Kontrast yoki "xato" ("Buni hamma notöğri qiladi");
  5. Vizual zarba: zoom, çaqnaş, tez kesiş.
- **Hook matni:** köpi bilan 6–7 söz, display şrift, kattaroq ölçam, ekranda kamida 1.5 s.
- **Ovoz:** Hook'da SFX yoki musiqa boşlanişi (riser, hit) bormi.
- **Hook → Body ötişi:** turi va davomiyligi. Bu ötiş videodagi eng kuçli ötiş böladi.

### BODY
- **Subtitr:** qaysi sözlar, 1- va 2-qator qoidasi, kiriş uslubi, kesişdan keyingi birinçi ibora qanday çiqadi.
- **Raqamlar:** counter (0 dan sanaladimi, qança vaqtda), rang va tekstura, izoh. Raqam aytilgan söz bilan bir kadrda yoki 2–3 kadr oldinroq çiqadi.
- **Ta'kid:** kalit söz rangi, plaşka, beyj, röyxat (1, 2, 3).
- **Motion va full screen:** qaçon gapiruvçidan grafikaga ötiladi, fon, ikonkalar, B-roll, ekran yozuvi.
- **Ritm:** blok necha soniya turadi, bloklar orasida pauza bormi, pattern interrupt.
- **Body içidagi ötişlar:** mavzu özgarganda qaysi ötiş.

### CTA (oxirgi ~3–5 s)
- **Bitta harakat.** CTA faqat bitta narsani söraydi.
- **Organik variant:** obuna böliş, komment qoldiriş, saqlaş yoki ulaşiş. Ikonka (yurak, komment, saqlaş) animatsiyasi, matn va ovozli CTA bilan sinxron.
- **Reklama varianti:** "Pastdagi tugmani bosing", "Batafsil", "Röyxatdan öting". Instagram tugmasi pastki 35% da turadi. Strelka yoki körsatkiç xavfsiz zonada turadi va pastga, tugmaga qarab harakatlanadi (pulsatsiya, sakraş).
- **Oxirgi kadr:** qança turadi (töliq öqilgandan keyin kamida 1.5–2 s), logo slot'i, ovoz qanday tugaydi.
- Matn ekranda bölsa, gapiruvçi ham CTA'ni ovozda aytadi.

---

## 4. Ish jarayoni

### 1-qadam. Kirişni aniqla
Foydalanuvçi aytmagan bölsa, söra:
- stil nomi (papka nomi kiçik harf va lotinça böladi);
- manba: namuna video, sözlar yoki ikkalasi;
- video turi: organik, reklama yoki ikkalasi;
- footage turi: gapiruvçi, B-roll, ekran yozuvi yoki faqat grafika.

### 2-qadam. Namunani analiz qil
Asboblar: `ffprobe`, `ffmpeg`, Python (PIL va numpy), Whisper. Videoni alohida papkaga qöy, Python'ni `-I` bilan işlat.
1. Pasport: ölçam, fps, davomiylik, audio.
2. Kesişlar: `ffmpeg -vf "select='gt(scene,0.3)',showinfo"`.
3. Kontakt varaqlar: har 0.5 s da 1 kadr, 6×4 tile.
4. Har effekt uçun kadrma-kadr lenta. Kiriş boşi va oxirini kadrda sana.
5. Ranglar: pipetka bilan bir neçta kadrdan örtaça HEX.
6. Şrift: harf şakllari (g, y, a, R, raqamlar). Nomi aniq bölmasa ⚠ va 2–3 muqobil, özbek harflarini qöllaşini tekşir.
7. Joylaşuv: markaz, kenglik, kadr % va px@1080.
8. Ovoz: SFX, musiqa, balandlik.
9. Matn: transkripsiya qil, ekranga çiqqan va çiqmagan sözlarni taqqosla.
10. Hook, Body va CTA çegaralarini top.

Namuna bölmasa (faqat tasvir), 2-bölim qoidalaridan foydalanib stilni noldan dizayn qil va har qarorni qisqa asosla.

### 3-qadam. Stilni yoz
`shablon.md` ni `.claude/skills/<stil>/SKILL.md` ga nusxa ol va töldir. Bölim tartibi özgarmaydi. Bölim işlatilmasa, "Bu stilda işlatilmaydi" deb yoz.

### 4-qadam. 2-bölim qoidalari bilan tekşir
Namunadagi qiymat qoidaga zid bölsa (masalan, 4 ta şrift yoki past kontrast), uni yoz va foydalanuvçiga ayt: "namunada şunday, lekin qoida böyiça..." Foydalanuvçi tanlaydi.

### 5-qadam. Reference kadrlar
`reference/` ga saqla: `hook_01.jpg`, `body_counter.jpg`, `cta_tugma.jpg`, `otish_piksel.jpg`. Har rasm 1 MB dan kiçik.

### 6-qadam. Sinov render
Stilni boşqa footage'ga qöllab 5–10 s sinov qil (render dvigateli: `arxiv/mars/engine/`). Namuna bilan yonma-yon taqqosla, telefon ölçamida kör va xavfsiz zona çiziqlarini ustiga qöyib tekşir.

### 7-qadam. Yakunla
- `.claude/skills/README.md` va `MEMORY.md` ga qöş.
- Commit va push qil.
- Foydalanuvçiga stilning 3–4 asosiy belgisini va ⚠ belgili hamma narsani ayt.

---

## 5. Sifat tekşiruvi
- [ ] Şrift: ≤2 oila, ≤3 qalinlik, özbek harflari tekşirilgan.
- [ ] Rang: ≤3 rang (oq va qoradan taşqari), rollari va 60-30-10 nisbati yozilgan, kontrast tekşirilgan.
- [ ] Brend slot'lari (ta'kid rangi, şrift, logo) belgilangan, logo stilga kirmagan.
- [ ] Har rang HEX, har vaqt s va kadr, har ölçam px@1080 da.
- [ ] Animatsiya: 3 tezlik darajasi, easing, ≤3 kiriş uslubi.
- [ ] Hook: birinçi kadr, 2–4 variant, Hook → Body ötişi.
- [ ] Body: subtitr, raqam, ta'kid, motion va ritm qoidalari.
- [ ] CTA: organik va reklama variantlari, oxirgi kadr.
- [ ] Xavfsiz zonalar içida, çap va öng çetlar bir xil.
- [ ] "Qilma" röyxatida kamida 5 band.
- [ ] Taxminiy qiymatlarga ⚠ qöyilgan va foydalanuvçiga aytilgan.

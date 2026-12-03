# Stil standarti

Har stil şu standartga javob beradi. Style Creator stil yasayotganda **har bandni** töldiradi: namunadan ölçab, foydalanuvçidan sörab yoki asoslab dizayn qilib. Böş band qolmaydi. Band stilda işlatilmasa, "işlatilmaydi" deb yoziladi.

Standart nima uçun kerak: Reels Editor istalgan stilni bir xil tartibda öqiydi. Stil 10 ta bölsa ham, 100 ta bölsa ham, hammasi bir xil bandlarga ega, şuning uçun Reels Editor "raqam çiqsa nima qilaman?" degan savolga har stilda javob topadi.

Kodlar (A1, C5 ...) stil fayli `STYLE.md` da ham xuddi şunday işlatiladi. Har qiymat `style.json` da raqam bilan ham yoziladi (komponentning `standard` maydoni kodni aytadi); dastur faqat `style.json` ni öqiydi.

---

## Limitlar (buzilmaydi)

| Narsa | Limit |
|---|---|
| Şrift oilasi | ≤ 2 (display + matn; bitta oila ham bölişi mumkin) |
| Qalinliklar | ≤ 3 jami |
| Rang | ≤ 3 (oq va qoradan taşqari), 60-30-10 nisbat |
| Matn kiriş uslubi | ≤ 3 asosiy (raqam va beyjning öz kirişi alohida hisoblanadi) |
| Ötiş turi | ≤ 3 |
| Tezlik darajasi | 3 (tez, örta, sekin) |
| Hook variantlari | 2–4 |
| Ekranda bir vaqtda | 1 matn bloki |
| Kontrast | matn ≥ 4.5:1, katta matn ≥ 3:1 |
| Brend | logo, brend nomi va brend rangi stilga kirmaydi, faqat slot |
| Reels Editor qoidalari | xavfsiz zona, simmetrik çetlar, öqişga ulguriş (öqiş vaqti + 1–2 s), asosiy obyektni yopmaslik. Stil bularni buzolmaydi, faqat qanday bajarilişini aytadi |

Namunada limit buzilgan bölsa (masalan, 4 ta şrift), Style Creator foydalanuvçiga aytadi va qaysi variant qolişini söraydi.

---

## Animatsiya parametrlari (har harakatlanuvçi komponent uçun)

Har komponent (C-bandlar) uçun quyidagi 9 parametr yoziladi. Variantlar röyxatidan tanlanadi, röyxatda yöq bölsa, yangi variant tasvirlab yoziladi.

| # | Parametr | Variantlar / birlik |
|---|---|---|
| 1 | **Kiriş turi** | pastdan / tepadan / çapdan / öngdan siljiş, fade, scale (pop), blur-in, typewriter (harf-harf), söz-söz, mask/wipe, counter (0 dan sanaş), uçib kiriş (motion blur bilan), aylanib kiriş |
| 2 | **Masofa** | siljiş px@1080, scale boşi (masalan 0.6 → 1.0), blur boşi px, burçak (°) |
| 3 | **Davomiyligi** | s va kadr @30 (tez / örta / sekin darajasidan biri) |
| 4 | **Velocity egri çizigi** | ease-out cubic, ease-out expo, ease-in-out, back (overshoot), spring (sakraş), linear |
| 5 | **Qanday töxtaydi** | yumşoq töxtaydi / ozgina oşib ketib qaytadi (overshoot %) / sakrab töxtaydi / keskin töxtaydi |
| 6 | **Kirişdagi effekt** | yöq / motion blur / gaussian blur / rang özgarişi (masalan coral → oq) / çaqnaş |
| 7 | **Turğan holat** | qimirlamaydi / sekin zoom (% / s) / sekin siljiş / pulsatsiya |
| 8 | **Ketiş** | tur (fade, pastga, blur-out, kesib yöqoladi), davomiyligi (odatda kirişning yarmi) |
| 9 | **Ovoz** | SFX yöq / whoosh / pop / click / hit / riser / ding |

Bir neçta element birga çiqsa: **stagger** (orasidagi keçikiş, s) va tartibi yoziladi.

**Blur, soya, glow çeti (buzilmaydi):** blur, motion blur, soya yoki glow heç qaçon to'rtburçak bölib kesilmaydi. Söz yoki element "qandaydir qutiga solingandek" körinmasligi kerak: yumşoq çet hamma tomonga erkin tarqaladi va fonda asta yöqoladi. Bu har stilda, har komponentda (subtitr, raqam, beyj, plaşka, logo) kirişda ham, ketişda ham amal qiladi. Effekt kuçi (blur radius, soya radius) style.json da aniq raqam bilan yoziladi, şunda Reels Editor kodi unga yetarli böş joy qoldiradi va tekşiradi.

---

## A. Umumiy

- **A1. Nom** (papka nomi: kiçik harf, lotin, masalan `mars`).
- **A2. Kayfiyat:** 3 söz (masalan "tez, texnologik, işonçli").
- **A3. Video turi:** organik / reklama / ikkalasi.
- **A4. Footage turi:** gapiruvçi / B-roll / ekran yozuvi / faqat grafika.
- **A5. Mohiyat:** 3–5 qator, stil boşqalardan nimasi bilan farq qiladi.
- **A6. Manba:** namuna video (nomi, ölçami, fps) yoki "noldan".

## B. Tokenlar

- **B1. Ranglar:** har rang HEX, roli (neytral / asosiy / ta'kid), ulushi, qayerda işlatiladi va qayerda işlatilmaydi. Gradient bölsa: ikki uçi va yönaliş.
- **B2. Şriftlar:** display va matn şrifti, qalinliklar, litsenziya (bepul / pullik), fayl qayerdan olinadi, özbek harflari (ö ğ ş ç ʻ) tekşiruvi, muqobil şrift.
- **B3. Ölçam şkalasi px@1080:** Hook, sarlavha, subtitr 1-qator, subtitr 2-qator, raqam, izoh, beyj matni.
- **B4. Harf va qator oraliği.**
- **B5. Tezlik darajalari:** tez / örta / sekin, s va kadr.
- **B6. Asosiy easing:** stilning "imzo" harakati.
- **B7. Matnni footage ustida öqilişi:** soyasiz / soya (radius, kuçi) / plaşka / fonni qoraytiriş. Qaysi holatda qaysi biri.
- **B8. Asosiy obyektga nisbatan joylaşuv:** matn gapiruvçining qaysi joyida turadi (köks, yuz tepasi...), mahsulot bölsa yozuv uning tepasidami, pastidami yoki yonidami, mahsulotga çiziq yoki strelka bilan ulanadimi.

## C. Komponentlar

Har komponent uçun: körinişi (şrift, ölçam, rang, şakl, burçak radiusi, padding çap = öng) + **9 animatsiya parametri**.

- **C1. Hook matni** (katta sarlavha).
- **C2. Subtitr, 1-qator.**
- **C3. Subtitr, 2-qator** (1-qatorga nisbatan ölçami va oraliği).
- **C4. Kalit söz ta'kidi:** rang, qalinlik, fon, underline yoki animatsiya.
- **C5. Raqam:**
  - kiriş: pastdan / tepadan / counter (0 dan sanaş) / scale / blur;
  - counter bölsa: qaysi sondan boşlanadi, davomiyligi, easing, raqam kattalaşadimi;
  - format: `1,000` / `1 000` / `1K`; birlik (%, $, söm) qayerda;
  - rang va tekstura (gradient, qirra, soya);
  - izoh (raqam tağida / yonida), uning kirişi.
- **C6. Beyj** (raqam + izoh bloki).
- **C7. Plaşka / pill** (qisqa yozuv fon bilan).
- **C8. Röyxat** (1, 2, 3): elementlar qanday ketma-ket çiqadi.
- **C9. Taqqoslaş** (yaxşi / yomon, oldin / keyin): ekran qanday bölinadi.
- **C10. Savol** (ekranda savol berilganda).
- **C11. Ikonkalar:** uslubi (çiziqli / tölğazilgan / emoji), ölçami.
- **C12. Full screen grafika:** fon, qaçon işlatiladi, gapiruvçiga qanday qaytiladi.
- **C13. Strelka / körsatkiç** (CTA uçun).
- **C14. Logo slot'i:** joyi, ölçami, qaysi qismda çiqadi, animatsiyasi.

## D. Ötişlar (≤ 3)

Har biri: nomi, körinişi, davomiyligi (kadr), ovozi, **qaçon işlatiladi** (Hook → Body, mavzu özgarişi, CTA ga ötiş, oddiy kesiş).

## E. Footage

- **E1. Crop:** yuz kadrning qaysi balandligida, ikki kişi bölsa qoidasi.
- **E2. Zoom:** punch-in qança (masalan 1.18×), qaçon; sekin zoom bormi.
- **E3. Rang:** kontrast, saturatsiya, "look".
- **E4. Kesiş ritmi:** örtaça kadr uzunligi (s).

## F. Ovoz

- **F1. Musiqa:** janr, BPM, nutq ostida balandligi (dB).
- **F2. SFX jadvali:** hodisa → tovuş → balandlik.
- **F3. Ritmga tuşiriş:** kesiş va animatsiya bit'ga tuşadimi.

## G. Hook (0 – ~3 s)

- **G1. Birinçi kadr:** 0-kadrda nima turadi (matn + harakat şart), muqova sifatida körinişi.
- **G2. Hook variantlari (2–4):** har biri uçun:
  - nomi va qaysi vaziyatda tanlanadi (savol, raqam, natija, kontrast, e'lon, vizual zarba);
  - vaqt jadvali: 0.0 s – nima, 0.3 s – nima, ...;
  - işlatiladigan komponentlar (C-kodlari).
- **G3. Hook → Body ötişi:** D dagi qaysi ötiş, ovozi.

## H. Body: vaziyat → yeçim

Reels Editor gapda nima uçrasa, şu jadvaldan qaraydi. Har qatorni töldir.

| Vaziyat | Nima çiqadi (C-kod) | Izoh |
|---|---|---|
| H1. Oddiy gap, kalit ibora | | |
| H2. Kesişdan keyingi birinçi ibora | | |
| H3. Raqam aytildi | | |
| H4. Röyxat (birinçi, ikkinçi...) | | |
| H5. Savol berildi | | |
| H6. Taqqoslaş, kontrast | | |
| H7. Mavzu özgardi | | |
| H8. Brend yoki mahsulot nomi | | |
| H9. Muhim fikr (ta'kid) | | |
| H10. Uzun tuşuntiriş (grafika kerak) | | |
| H11. Pauza yoki "böş" joy | | |

- **H12. Ritm:** blok necha soniya turadi, pattern interrupt necha soniyada.

## I. CTA (oxirgi ~3–5 s)

- **I1. Organik:** obuna / komment / saqlaş / ulaşiş: matn, ikonka va animatsiya.
- **I2. Reklama:** "pastdagi tugmani bosing": strelka, uning harakati, tugma zonasi.
- **I3. Oxirgi kadr:** nima turadi, qança turadi, logo slot'i, ovoz qanday tugaydi.

## J. Qilma

Kamida 5 band: bu stilda nima hech qaçon qilinmaydi.

Har stilda doim bor (standart özi talab qiladi):
- Blur, soya yoki glow çeti to'rtburçak bölib kesilmaydi, element qutiga solingandek körinmaydi.

## K. Aniq bölmaganlar

⚠ belgili hamma taxminiy qiymatlar va sababi.

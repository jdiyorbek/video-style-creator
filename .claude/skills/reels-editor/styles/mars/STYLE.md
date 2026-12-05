# Mars stili

> Fayl: `.claude/skills/reels-editor/styles/mars/STYLE.md`. Bandlar `style-creator/standart.md` kodlariga mos.
> Holat: **qoralama, sinov kutilmoqda**. Oxirgi yangilaniş: 2026-12-03.
> Belgilar: **[ölçangan]** namunadan olingan; **[taklif]** namunada yöq, stil ruhida dizayn qilingan; ⚠ aniq emas.
> Namuna 720×1280 @25 fps edi. Hamma qiymat 1080×1920 @30 fps ga qayta hisoblangan.

## A. Umumiy
- **A1. Nom:** `mars`
- **A2. Kayfiyat:** tez, texnologik, energik.
- **A3. Video turi:** ikkalasi (organik va reklama). Namuna organik e'lon edi, reklama varianti [taklif].
- **A4. Footage turi:** gapiruvçi (talking head), kameraga qarab gapiradi.
- **A5. Mohiyat:**
  - Plaşkasiz oq matn gapiruvçining köksida turadi.
  - Ta'kid rangi bitta: töq sariq-qizil. Qolgani oq.
  - Harakat tez va "elektron": typewriter, blur, motion blur, çaqnaş.
  - Footage xotirjam, grafika tez. Stil şu kontrastga qurilgan.
- **A6. Manba:** Mars IT maktabi tanlov e'loni Reels'i (35.7 s, 720×1280, 25 fps). Kadrlar `reference/` da, eski töliq tahlil `arxiv/mars/SKILL.md` da.

## B. Tokenlar

**B1. Ranglar** [ölçangan]
| Rol | HEX | Ulushi | Qayerda | Qayerda emas |
|---|---|---|---|---|
| Neytral | `#FFFFFF` (matn) + footage | ≈60% | hamma matn | — |
| Asosiy | `#F04014` (Mars qizil-sariq) | ≈30% (grafikada) | beyj va plaşka fonlari | oddiy matn rangi sifatida |
| Ta'kid (brend slot'i) | `#F05028` (coral) | ≈10% | typewriter izi | uzoq turadigan matnda |
| Gradient | `#FF4F21` → `#FA9868` (tepadan pastga) | — | faqat counter raqam | boşqa joyda |

- Raqam "teksturasi": tepasi töq qizğiş-sariq, pasti oç şaftoli; harf çetida ingiçka oç qirra (`#FFE4D6`, 55%), taşqarida yengil soya (radius 10, 45%).
- Beyj va plaşka: tekis `#F04014`, yuqoridan pastga ≈12% yengil gradient, ingiçka (3 px) yarim şaffof oq ramka (`#FFFFFF` 67%), soya.
- Brend rangi berilsa: `#F04014`, `#F05028` va gradient boşi brend rangiga almaştiriladi, gradient oxiri şu rangning oç varianti böladi.

**B2. Şriftlar**
| Rol | Şrift | Qalinliklar | Litsenziya / fayl | Özbek harflari |
|---|---|---|---|---|
| Display | Gilroy ⚠ (namunadan körib aniqlangan) | Bold, ExtraBold (raqam) | pullik. Örniga: **Manrope** (`fonts/Manrope.ttf`, OFL, bepul) | Manrope'da ö ğ ş ç bor, **ʻ (U+02BB) yöq** → örniga ‘ (U+2018) |
| Matn | Gilroy / Manrope | Medium, Medium Italic (beyj izohi) | — | yuqoridagidek |

- Bitta oila, jami 3 qalinlik: Bold, Medium, ExtraBold. (Beyj izohidagi Italic Medium'ning qiya varianti, qalinlik emas.)
- Stroke yöq.

**B3. Ölçam şkalasi (px@1080)** [ölçangan, Vektor sinovida tasdiqlangan]
| Hook | Sarlavha | Subtitr 1 | Subtitr 2 | Raqam | Izoh | Beyj |
|---|---|---|---|---|---|---|
| logo ≈55% kenglik yoki 1-qator | = subtitr 1 | Bold 108 | Medium 66 | Bold ≈200 (raqam balandligi ≈145) | Bold 66 | raqam ExtraBold 118, izoh SemiBold Italic 64 |

- **B4. Oraliqlar:** 1-qator markazi cy−110, 2-qator cy+28 (qatorlar zich, 2-qator 1-qatorga taqalib turadi). Raqam izohi raqam markazidan +92 px pastda. Harf oraliği standart (0).
- **B5. Tezlik:** tez = 0.12–0.20 s (4–6 kadr); örta = 0.23–0.40 s (7–12 kadr); sekin = 0.6–1.2 s (18–36 kadr).
- **B6. Asosiy easing:** ease-out (cubic). Counter'da ease-out-expo: 0 → 6 → 39 → 109 → 219 → 340 → 431 → 481 → 499 → 500.
- **B7. Öqiliş yeçimi:** töq kiyim fonida soya yöq. Oç fon (oq futbolka, yorqin devor) bölsa: matn tağida yumşoq soya (radius 16, kuçi 0.55) [Vektor sinovidan]. Plaşka qöşilmaydi.
- **B8. Asosiy obyektga nisbatan joylaşuv:**
  - Gapiruvçi: matn köksda, kadr balandligining ≈47–55% (cy ≈ 1290–1390 px). Yuz, oğiz, qöl va mikrofon ustiga tuşmaydi; mikrofon köksda bölsa, matn ozroq pastga yoki tepaga suriladi.
  - Mahsulot [taklif]: narx va nomi mahsulotning **tepasida yoki pastida**, markaz böyiça tekislanadi, mahsulotni yopmaydi. Ulaş çizigi yoki strelka yöq (stil ikonka işlatmaydi).

## C. Komponentlar

### C1. Hook matni
Körinişi: Hook'da alohida katta sarlavha yöq. Hook logo (C14), subtitr (C2–C3) va raqam (C5) bilan quriladi. Logo bölmasa, birinçi fraza typewriter (C2, B-uslub) bilan çiqadi.

### C2. Subtitr, 1-qator
Körinişi: Bold 108, oq, markazda, 1–3 söz. Ikki kiriş uslubi bor:

**A-uslub: söz-söz blur** (asosiy) [ölçangan]
| Kiriş | Masofa | Davomiyligi | Velocity | Töxtaşi | Effekt | Turğan holat | Ketiş | Ovoz |
|---|---|---|---|---|---|---|---|---|
| gap boşidan sözlar ketma-ket (stagger 0.09 s), öz joyida oçiladi [foydalanuvçi qarori, 2026-12-03; namunada: nutq bilan birga] | söz kengligining 15% öngdan çapga | 0.34 s (8–9 kadr) | ease-out expo | yumşoq | blur 16 px → 0, şaffoflik 0 → 1 | qimirlamaydi | joyida fade + yengil blur, 0.12–0.25 s | yöq ⚠ |

**B-uslub: typewriter** (stil imzosi) [ölçangan]
| Kiriş | Masofa | Davomiyligi | Velocity | Töxtaşi | Effekt | Turğan holat | Ketiş | Ovoz |
|---|---|---|---|---|---|---|---|---|
| harfma-harf, çapdan öngga | — | ≈26 harf/s | linear (bir tekis) | keskin | yangi harf `#F05028`, söz tugagaç 0.12 s keyin 0.28 s içida çapdan öngga oqqa ötadi | qimirlamaydi | A bilan bir xil | yöq ⚠ |

**C-uslub: siljib to'planiş** (A-uslub örniga) [foydalanuvçi reference'i, 2026-12-05]
| Kiriş | Masofa | Davomiyligi | Velocity | Töxtaşi | Effekt | Turğan holat | Ketiş | Ovoz |
|---|---|---|---|---|---|---|---|---|
| gap boşidan sözlar ketma-ket (0.22 s) öngdan keladi; kelayotganda oldingi sözlar çapga surilib, qator doim markazda qoladi | 120 px öngdan | 0.7 s | ease-out (cubic) | juda yumşoq | blur 7 px → 0, şaffoflik 0 → 1 (0.22 s), rang oq | qimirlamaydi | A bilan bir xil | yöq |

- Oddiy yozuvlar uçun ikki kiriş: B (typewriter) va C (siljib to'planiş). A (blur) endi işlatilmaydi (foydalanuvçi: "blur bölib çiqmayapti, faqat çetdan çiqyapti" deb reference berdi).
- A va B uslubida qatorning joyi oldindan markazlanadi: sözlar yakuniy joyida çiqadi. C uslubida qator söz qöşilgan sari markazdan kengayadi.
- **Gap (chunk) böyiça yoziliş** [foydalanuvçi qarori, 2026-12-03]: gap boşlanişi bilan butun gap bir tekis yozila boşlaydi va oxirgi söz aytilganda (+0.35 s) tugaydi. Har söz özi aytilişini kutmaydi. Tezlik gapdan hisoblanadi, 6–26 harf/s oraliğida (`style.json` → `typewriter.pace`).
- Töliq gap kamida 1.0 s turadi: kerak bölsa typewriter 34 harf/s gaça tezlaşadi, blur stagger 0.04 s gaça qisqaradi (`pace_max_rate`, `stagger_min`).

### C3. Subtitr, 2-qator
Medium 66, oq, 2–4 söz. 1-qator unga yaqin turadi: 1-qator pasti bilan 2-qator tepasi orasi 14 px, xuddi bitta blokdek [foydalanuvçi qarori, 2026-12-04] (`line1.gap`). Kiriş 1-qator bilan bir xil uslubda, sözlar nutq vaqti böyiça davom etadi.

### C4. Kalit söz ta'kidi
**Katta kalit söz** [foydalanuvçi qarori, 2026-12-04]: gapning muhim sözi 1-qatorda ExtraBold, katta harfda, **asosiy ranglarda** (`number_top` #FF4F21 → `primary` #F04014 gradient; oqqa yaqin och rang işlatilmaydi [foydalanuvçi, 2026-12-04]). Uning eni 2-qator eniga teng (bitta çiziqda, blok töğri törtburçak bölib turadi): şrift 120–230 px oralığida şunga moslanadi. 1-qator 2-qatorga yaqin, orasi 14 px. 2-qatorda Medium 66 qisqa izoh (masalan IT PARK / kompaniyalari uchun, TARIFLAR / eng minimal, kamaytirilgan).
- Hammasi katta qilinmaydi: videoda 4–5 ta eng muhim joy. Qolgan joylarda töliq gap yoki uning ma'nosi oddiy subtitr bilan. Kiriş C2 bilan bir xil (A yoki B uslub). `style.json` → `subtitle.key`, timeline'da `"key": true`.
Kalit sözni boşqa rangda qoldiriş yoki underline **işlatilmaydi**; typewriter'ning coral izi qoladi.

### C5. Raqam [ölçangan]
**Kiriş: elastik pop** [foydalanuvçi qarori, 2026-12-05]: raqam 0 dan kattalaşadi, joyidan taxminan 13% kattaroq bölib ketadi va bitta elastik sakraş bilan 0.75 s da töxtaydi; sanaş (count) bir vaqtda ketadi (`style.json` → `number.enter.scale_elastic`).

Körinişi: Bold ≈200 px, B1 gradient + qirra + soya, markazda. Format: mingliklar vergul bilan (`6,000`). Birlik (%, $, söm) raqamdan keyin, xuddi şu uslubda, kiçikroq (≈60%) [taklif].

| Kiriş | Masofa | Davomiyligi | Velocity | Töxtaşi | Effekt | Turğan holat | Ketiş | Ovoz |
|---|---|---|---|---|---|---|---|---|
| **counter**: 0 dan sanaydi va kattalaşadi | scale 0.3 → 1.0 | 0→N: 0.40 s (12 kadr) | ease-out-expo | yumşoq | sanaş paytida gorizontal motion blur | qimirlamaydi | fade + blur, 0.2 s | yöq ⚠ |

- Raqam nutqda aytilgan kadrda çiqadi. Şu payt oldingi matn fade bilan ketadi.
- **Izoh** (raqam tağida, +92 px): A-uslubda söz-söz çiqadi, raqam sanab bölgandan keyin.
- **Qayta sanaş** (masalan 500 → 6,000): eski izoh fade bilan ketadi, raqam 0.5–0.6 s sanaydi (scale özgarmaydi, motion blur bilan), keyin yangi izoh.

### C6. Beyj [ölçangan]
**Kiriş: pastdan elastik** [foydalanuvçi qarori, 2026-12-05]: beyj 340 px pastdan, 0.88 kattalikdan köt'arilib çiqadi, joyidan sal yuqoriga ötib ketadi va 1–2 marta yumşoq tebranib 0.95 s da töxtaydi (`style.json` → `badge.enter_badge`). Öngdan uçib kiriş beyj uçun işlatilmaydi.

Körinişi: çapda kvadrat raqam bloki (168×168, radius 34, ExtraBold 118, oq), öngda pill (balandligi 116, radius 26, SemiBold Italic 64), ikkalasi `#F04014` asosida yengil vertikal gradient (tepasi biroz oçroq, pasti biroz töqroq, `gradient_strength` 0.22; bir xil tekis rang emas) [foydalanuvçi, 2026-12-03], oq ramka va soya. Kenglik ≈65%.

| Kiriş | Masofa | Davomiyligi | Velocity | Töxtaşi | Effekt | Turğan holat | Ketiş | Ovoz |
|---|---|---|---|---|---|---|---|---|
| uçib kiriş: öngdan, pastdan yoki çap-pastdan | öngdan 900 px; pastdan 420 px; çap-pastdan (−700, +420) | 0.20 s (6 kadr) | ease-out cubic | çap-pastdan kelganda −9° qiyşiq kelib 0.13 s da tekislanadi (≈2.5° overshoot) | kuçli yönalişli motion blur | qimirlamaydi | joyida fade, 0.17 s | yöq ⚠ |

- Beyj çiqişidan oldin eski matn ≈0.3 s fade bilan ketadi.

### C7. Plaşka / pill [ölçangan]
Körinişi: `#F04014`, balandlik = şrift × 1.5, radius 22, Bold 78, oq matn, ramka va soya. Ikkinçi plaşka birinçisining tağiga keladi.
| Kiriş | Masofa | Davomiyligi | Velocity | Töxtaşi | Effekt | Turğan holat | Ketiş | Ovoz |
|---|---|---|---|---|---|---|---|---|
| pastdan uçib (asosiy), brend nomi uçun öngdan | 420 px / 900 px | 0.20 s | ease-out cubic | yumşoq | motion blur | qimirlamaydi | fade 0.17 s | yöq ⚠ |
- Stagger: ikkinçi plaşka birinçisidan ≈0.5–1.0 s keyin, nutqqa qarab.

### C8. Röyxat
Har band alohida beyj (C6): `[1] Soha tanlaş`, keyin `[2] ...`. Bir vaqtda bitta beyj; yangisi kelişidan oldin eskisi ketadi. [Vektor sinovidan]

### C9. Taqqoslaş [taklif]
Ikki plaşka (C7) ustma-ust: birinçisi pastdan, ikkinçisi 0.5–1.0 s keyin. Ekran bölinmaydi.

### C10. Savol [taklif]
Typewriter (B) bilan, 1 qator. Savol belgisi ham oq. Javob alohida blok bölib keyin çiqadi.

### C11. Ikonkalar
**Işlatilmaydi** [ölçangan]. Ikonka, emoji va progress bar yöq.

### C12. Full screen grafika
**Işlatilmaydi** [ölçangan]. Hamma grafika footage ustida turadi.

### C13. Strelka / körsatkiç
Namunada yöq. Reklama CTA uçun [taklif]: alohida strelka yöq, örniga C7 plaşka "Pastdagi tugmani bosing" pastdan uçib keladi va har 0.8 s da yengil sakraydi (8 px pastga, ease-in-out). ⚠ Strelka kerakmi, foydalanuvçi aytişi kerak.

### C14. Logo slot'i [ölçangan]
Hook'ning boşida (0.0 s): kenglik ≈55%, markazda, pastdan blur bilan çiqadi (0.3 s, ease-out). CTA oxirida ham qaytişi mumkin [taklif]. Logo berilmasa, slot böş qoladi va Hook B-uslub matn bilan boşlanadi.

## D. Ötişlar [ölçangan]
**Foydalanuvçi qarori (2026-12-03): ötiş işlatilmaydi, hamma joyda oddiy kesiş.** Piksel, diagonal va mozaika ötişlar sinab körildi, yoqmadi. Quyidagi jadval faqat ma'lumot uçun; foydalanuvçi aniq sörasagina işlat.

| Nomi | Körinişi | Kadr @30 | Ovoz | Qaçon |
|---|---|---|---|---|
| Oq çaqnaş (asosiy) | kadr 4 kadrda oqarib ketadi, 2–3 kadr toza oq, yangi sahna iliq sariq light leak bilan oçiladi | 10 kadr (≈0.35 s) | yöq ⚠ | oddiy sahna almaşişi |
| Mozaika kesib ötiş (asosiy kuçli) [foydalanuvçi qarori va namuna kadri, 2026-12-03] | videoning öziga mozaika polosasi öng-pastki burçakdan 45° bilan tez kirib keladi, ≈7 kadr butun ekranni yopib sekinlaydi, keyin çap-yuqoriga tez çiqib ketadi. Kvadratlar deyarli bir xil (40–54 px). Kesiş payti mozaika deyarli oppoq bölib oqaradi (92%), keyin oqlik teskari kamayadi. Butun ekran payti içida asosiy rangli (`#F04014`) kubikçalar va 2–4 katakli qisqa qatorlar (katakning ≈2.5%). Polosa örtasi kesiş çizigi. Kod: `mosaic_cut` | 10 + 10 = 20 kadr (≈0.67 s) | yöq ⚠ | Hook → Body, Body → CTA, raqamlar bölimidan oldin |
| Diagonal kesib ötiş (eski: foydalanuvçi bir xil rangni xohlamadi) | `#F04014` tekis polosa öng-pastki burçakdan 45° bilan kirib, ekranni töliq yopadi (kesiş şu payt), keyin çap-yuqoriga çiqib ketib yangi sahnani oçadi. Çetlari keskin: blur, swipe, xiralik yöq. Kod: `diag` | 6 + 1 + 6 = 13 kadr (≈0.43 s) | yöq ⚠ | Hook → Body, Body → CTA, raqamlar bölimidan oldin |
| Piksel çaqnaş (eski, işlatilmaydi: foydalanuvçi xira deb rad etdi) | kadr 40–60 px bloklarga bölinadi, ustidan töq sariq-sariq-qizil leak (tint 75%), 2 kadr oq, bloklar tarqalib yangi sahna | 13–14 kadr (≈0.45 s) | yöq ⚠ | Hook → Body, katta mavzu özgarişi, raqamlar bölimidan oldin, CTA ga ötiş |
| Whip pan | gorizontal kuçli motion blur bilan surilib almaşadi | 7 kadr | yöq ⚠ | vaqtni "ötkazib yuboriş", videoda bir marta |

- Ötiş doim nutqdagi pauzaga tuşadi.
- Ötişdan keyingi birinçi fraza **doim** typewriter (B).

## E. Footage
- **E1. Crop:** örta plan (beldan yuqori), gapiruvçi markazda. Yuz kadrning yuqori ≈40% içida (köz çizigi ≈ 22–25% balandlikda), köks matn uçun böş qoladi. Ikki kişi bölsa: gapirayotgan odamga crop; oxirgi xulosa yoki CTA da ikkalasi umumiy kadrda (xira fon + töliq kadr).
- **E2. Zoom:** har ikkinçi kesişda punch-in 1.18× [Vektor sinovidan]. Sekin zoom yöq.
- **E3. Rang:** töyingan va yorqin: kontrast ≈1.06, saturatsiya ≈1.2, yengil keskinlik. Teri iliq.
- **E4. Kesiş ritmi:** sahna 3–5 s. Harakat kadri (matnsiz "nafas") ≈4 s gaça bölişi mumkin.

## F. Ovoz
- **F1. Musiqa:** fonda past, nutq asosiy. Janr ⚠ aniqlanmagan.
- **F2. SFX:** namunada topilmadi ⚠ (quloq bilan tekşiriş kerak).

| Hodisa | Tovuş | Balandlik |
|---|---|---|
| — | yöq ⚠ | — |

- **F3. Ritm:** ötişlar nutq pauzasiga tuşadi, musiqa bit'iga emas.

## G. Hook
- **G1. Birinçi kadr:** 0-kadrda logo (bölsa) yoki typewriter'ning birinçi harflari, gapiruvçi kadrda. Böş kadr yöq.
- **G2. Variantlar:**

| Variant | Qaçon tanlanadi | Vaqt jadvali | Komponentlar |
|---|---|---|---|
| 1. Raqam hook [ölçangan] | gapda boşida raqam yoki natija bor | 0.0 logo → 1.2 fakt (A) → 2.4 raqam counter + izoh → 3.8 mozaika kesib ötiş | C14, C2, C5 |
| 2. Fakt hook [taklif] | raqam yöq, kuçli bir gap bor | 0.0 typewriter 1-qator → 0.8 2-qator (A) → ~3.0 mozaika kesib ötiş | C2 (B), C3 |
| 3. E'lon hook [taklif] | sana, muddat, tanlov, aksiya | 0.0 typewriter sarlavha → 1.5 beyj `[6] Dekabrgaça` öngdan → ~3.0 mozaika kesib ötiş | C2 (B), C6 |

- **Hook tablosi (asosiy hook, foydalanuvçi qarori 2026-12-03, reference: "BOYIB KETISH FORMULASI"):** Hook'da subtitr çiqmaydi. Örniga bitta tablo: savolning qisqa, lekin ma'nosi saqlangan varianti, katta harflar bilan, 1–2 qator (masalan "BANK NIMAGA / QARAYDI?"). Tablo töq jigarrang (`#3A190C`, 90%, yengil gradient), to'q sariq ramka (`#E9642C`, 4 px), radius 26; matn ExtraBold, to'q sariq gradient (`#FFB57E` → `#F2581C`), yengil soya. Kiriş: şaffoflik 0 → 1 (0.35 s) va 110 px pastdan yuqoriga ko'tariladi (0.55 s, ease-out). Keyin havoda sekin suzib turadi (±9 px, 2.6 s davr). Ketiş: animatsiyasiz, keyingi kadrga kesilganda birdan yöqoladi. Kod: `hook_card`.
- **G3. Hook → Body ötişi:** mozaika kesib ötiş (D), nutq pauzasida. Body → CTA ham şunday.

## H. Body: vaziyat → yeçim
| Vaziyat | Nima çiqadi | Izoh |
|---|---|---|
| H1. Oddiy gap | C2 + C3, A-uslub (söz-söz blur) | faqat kalit ibora |
| H2. Kesişdan keyingi birinçi ibora | C2, B-uslub (typewriter) | har doim |
| H3. Raqam | C5 counter + izoh | oldingi matn ketadi |
| H4. Röyxat | C8: har band alohida beyj | bitta-bitta |
| H5. Savol | C10, typewriter [taklif] | |
| H6. Taqqoslaş | C9: ikki plaşka [taklif] | |
| H7. Mavzu özgardi | oq çaqnaş; katta burilişda mozaika kesib ötiş | |
| H8. Brend nomi | C7 plaşka öngdan uçib [Vektor sinovidan] | logo bölsa, logo emas, faqat nom |
| H9. Muhim fikr | C2 B-uslub (typewriter) | |
| H10. Uzun tuşuntiriş | bloklarga bölinadi (1–2 qator), full screen yöq | |
| H11. Pauza | matn öqişga ulguriş qoidasi böyiça qoladi; pauza > 2 s bölsa, matnsiz "nafas" kadri | |

- **H12. Ritm:** blok öqiş vaqti + 1–2 s turadi (Reels Editor 1.4). Sahna 3–5 s da almaşadi.

## I. CTA
- **I1. Organik:** [ölçangan] CTA alohida dizaynsiz, subtitr bilan: oq çaqnaş → typewriter `Şoşiling / ishtirok etiş uçun`, keyin `6-dekabr / oxirgi kun`. Obuna yoki komment söralsa [taklif]: typewriter `Obuna böling` + C7 plaşka bilan nima uçun (masalan `Har kuni foydali video`).
- **I2. Reklama:** [taklif] mozaika kesib ötiş → typewriter asosiy taklif → C7 plaşka `Pastdagi tugmani bosing` pastdan, xavfsiz zonaning pastki çegarasidan yuqorida (y ≤ 1250), sakraydi (C13).
- **I3. Oxirgi kadr:** oxirgi blok töliq öqilgandan keyin 1.5–2 s turadi. Namunada video Mars studiyasi fonida tugaydi. Logo slot'i [taklif]. Ovoz: musiqa 0.5 s fade.

## J. Qilma
- Ta'kid rangini oddiy matn rangi qilib işlatma: qizil faqat typewriter izida, raqamda, beyj va plaşkada.
- Matnga stroke qöşma. Soya faqat B7 holatida.
- Matnni yuz, qöl, mikrofon yoki mahsulot ustiga qöyma.
- Ekranga bir vaqtda ikkita matn blokini çiqarma.
- Grafikada boşqa rang (kök, yaşil) işlatma.
- Oddiy cross-dissolve ötiş işlatma.
- Ikonka, emoji va full screen grafika qöşma.

## K. Aniq bölmaganlar (⚠)
- Şrift Gilroy ekani tasdiqlanmagan; Manrope örniga işlatiladi.
- SFX va musiqa janri quloq bilan tekşirilmagan.
- Reklama CTA (I2, C13) va G2 dagi 2–3-variantlar namunada yöq, taklif.
- Mahsulot bilan işlaş (B8) namunada yöq, taklif.

## Reference kadrlar (`reference/`)
- `umumiy_01..06.jpg`: butun namuna video, har 0.5 s da bitta kadr
- `soz_blur_kirish.jpg`: C2 A-uslub
- `typewriter.jpg`: C2 B-uslub
- `counter_0_500.jpg`, `counter_500_6000.jpg`: C5
- `beyj_kirish.jpg`, `beyj_ketish.jpg`: C6
- `otish_oq_chaqnash.jpg`, `otish_piksel_chaqnash.jpg`, `otish_whip.jpg`: D

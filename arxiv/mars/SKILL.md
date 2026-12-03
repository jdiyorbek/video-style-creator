---
name: mars
description: "Mars" video uslubi. Gapiruvçi (talking head) informatsion va reklama Reels uçun mölçallangan. Belgilari: plaşkasiz oq matn, töq sariq-qizil ta'kid, harfma-harf "yozilib" çiqadigan matn, 0 dan sanaladigan counter raqamlar, uçib keladigan beyjlar, oq va piksel çaqnaş ötişlari. Mars uslubida montaj qilişda, matn yoki animatsiya qiymati kerak bölganda işlat.
---

# Mars uslubi (ESKI FORMAT, ARXIV)

> Yangi versiya: `.claude/skills/reels-editor/styles/mars/STYLE.md`. Reference kadrlar öşa papkaga köçirildi.

**Manba:** Mars IT maktabi tanlov e'loni Reels'i (35.7 s, 720×1280, 25 fps). Kadrlar `reference/` papkasida.
**Ölçov:** vaqtlar kadrda (25 fps) va soniyada berilgan. Ölçamlar 1080×1920 uçun qayta hisoblangan.

## Uslubning mohiyati
- Gapiruvçi kadr markazida turadi, matn esa uning köksiga joylaşadi. Töq kostyum tabiiy fon vazifasini bajaradi, şuning uçun matnga plaşka ham, soya ham kerak emas.
- Ta'kid rangi bitta: töq sariq-qizil (Mars rangi). Qolgan hamma narsa oq.
- Harakat tez va "elektron": typewriter, blur, motion blur, oq çaqnaş.
- Footage xotirjam, grafika esa tez. Uslub şu kontrastga qurilgan.

---

## 1. Ranglar

| Rol | HEX | Qayerda işlatiladi |
|---|---|---|
| **Ta'kid** (Mars qizil-sariq) | `#F04014` | beyj fonlari |
| **Typewriter izi** | `#F05028` | endigina yozilayotgan harflar |
| **Raqam gradienti** | `#FF4F21` → `#FA9868` | counter raqamlar (yuqoridan pastga) |
| **Asosiy matn** | `#FFFFFF` | barça matnlar |
| **Neytral fon** | footage | gapiruvçining töq kök-kulrang kostyumi |

**Raqamning "teksturasi".** Raqam tekis qizil emas:
- yuqorisi töq qizğiş-sariq, pastga qarab oç şaftoli rangiga ötadi;
- harf çetida ingiçka oç (oq-pushti) qirra bor (bevel yoki inner glow);
- tashqarisida juda yengil töq soya bor.

Natijada raqam "yaltiroq metall-şaftoli" bölib körinadi.

**Beyj:** tekis `#F04014` fon, ingiçka (≈2 px @1080) yarim şaffof oq ramka va yengil soya.

## 2. Şriftlar

- **Asosiy şrift: Gilroy** yoki unga juda yaqin geometrik grotesk. Belgilari: g bir qavatli, y dumi tekis, a ikki qavatli, o deyarli doira.
  ⚠ Nomi videodan körib aniqlangan, tasdiqlanmagan. Muqobil variantlar: Manrope, Google Sans.
- **Qalinliklar:**
  - **Bold**: 1-qator, raqamlar va plaşka matnlari (F.I.SH)
  - **Regular/Medium**: 2-qator
  - **Medium Italic**: beyj içidagi izoh ("Dekabr kuni", "Dekabrgacha")
- Matnda stroke ham, soya ham yöq.

## 3. Matn turlari

Hamma matn **gorizontal markazda**, vertikal bölib esa kadr balandligining **≈47–55%** qismida (gapiruvçining köksida) turadi.

| # | Tur | Misol | Şrift va kattalik @1080×1920 | Rang |
|---|---|---|---|---|
| 1 | **Hook logo** | `mars°` | brend logotipi, kenglik ≈55% | oq, ° belgisi qizil |
| 2 | **Subtitr, 1-qator** | `Tanlovda` | Bold, ascender ≈80 px (şrift ≈110 px) | oq |
| 3 | **Subtitr, 2-qator** | `ishtirok etiş uçun` | Regular, 1-qatorning ≈60%i (≈66 px), 1-qatorga zich taqalib turadi | oq |
| 4 | **Counter raqam** | `500`, `6,000` | Bold, raqam balandligi ≈7.5% kadr (≈145 px) | gradient |
| 5 | **Raqam izohi** | `coin`, `coindan`, `sovğa qilinadi` | Bold, 2-qator ölçamida, raqam tağida | oq |
| 6 | **Raqamli beyj** | `[28] Dekabr kuni` | çapda kvadrat raqam bloki (Bold), öngda pill (Medium Italic), kenglik ≈65% | oq, fon `#F04014` |
| 7 | **Plaşkali matn** | `F.I.SH`, `ID raqam` | Bold, plaşkalar bir-birining tağida turadi | oq, fon `#F04014` |
| 8 | **CTA** | `Şoşiling / ishtirok etiş uçun`, `6-dekabr / oxirgi kun` | 2 qatorli subtitr bilan bir xil, alohida dizayni yöq | oq |

**Matn qoidalari:**
- Ekranda bir vaqtda faqat **bitta blok** turadi: 2 qator, yoki raqam bilan izohi, yoki 1–2 beyj.
- 1-qatorga 1–3 söz, 2-qatorga 2–4 söz sığadi.
- Yangi blok çiqiş uçun eskisi ketişi kerak, ular ustma-ust tuşmaydi.

## 4. Animatsiya

### Tezlik darajalari
| Daraja | Kadr | Soniya | Qayerda |
|---|---|---|---|
| Tez | 3–5 | 0.12–0.2 | ketiş, motion blur bilan kiriş |
| Örta | 6–10 | 0.24–0.4 | söz kirişi, 0→N counter, ötişlar |
| Sekin | 15+ | 0.6+ | qayta sanaş (500→6,000) |

**Easing:** hamma kirişlar **ease-out**, ya'ni tez boşlanib sekin tugaydi. Counter ham şunday sanaydi: 0 → 6 → 39 → 109 → 219 → 340 → 431 → 481 → 499 → 500.

### Çiqiş uslublari

**A. Söz-söz blur** (asosiy subtitr)
- Har söz nutq bilan sinxron çiqadi.
- Söz şaffof, kuçli blur bilan va öz joyidan biroz öngda (söz kengligining ≈20–30%i) paydo böladi.
- 5–6 kadr içida tiniqlaşib, çapga öz joyiga keladi.
- Qatorning joylaşuvi oldindan markazlab qöyilgan, sözlar yakuniy joyida "oçiladi".

**B. Typewriter**: Mars uslubining imzosi
- Matn harfma-harf yoziladi, tezligi ≈1 harf/kadr (≈25 harf/s).
- Yangi harflar `#F05028` rangda çiqadi.
- Söz yozilib bölgaç, rang çapdan öngga gradient bölib 6–8 kadrda oqqa ötadi. Ya'ni yozuv orqasidan qizil iz yugurib boradi.
- **Qaçon:** har bir ötişdan keyingi birinçi fraza **doim** şu uslubda çiqadi. Keyingi frazalar asosan A uslubida, ba'zan yana B.

**C. Counter raqam**
1. Raqam nutqda aytilgan payt çiqadi.
2. Şu payt oldingi matn fade va blur bilan ketadi.
3. Raqam kiçik (≈30%) "0" dan boşlanadi va sanaş davomida 100% gaça kattalaşadi. Bu vaqtda harakat blur'i bor.
4. 0→500 sanaş 9–10 kadr (≈0.4 s) davom etadi, ease-out bilan.
5. Keyin izoh A uslubida söz-söz çiqadi.
6. **Qayta sanaş (500→6,000):**
   - eski izoh fade bölib ketadi;
   - raqam gorizontal motion blur bilan ≈0.5–0.6 s sanaydi;
   - mingliklar vergul bilan ajratiladi (`6,000`);
   - yangi izoh A uslubida çiqadi.

**D. Beyj va plaşka**
- **Kiriş:** kadr çetidan (öngdan, pastdan yoki çap-pastdan) kuçli yönalişli motion blur bilan uçib keladi, 4–6 kadrda.
- Ba'zan −8…−10° qiyşiq kelib, 3–4 kadrda tekislanadi (yengil overshoot).
- Ikkinçi plaşka (`ID raqam`) birinçisining tağiga pastdan uçib keladi.
- Beyj çiqişidan oldin eski matn ≈8 kadr sekin fade bölib ketadi.
- **Ketiş:** joyida oddiy fade bilan, 4–5 kadrda, harakatsiz.

### Matnning ketişi
- Matn bloki joyida fade va yengil blur bilan 3–8 kadrda ketadi, siljimaydi.
- Ötiş bölganda matn ötiş bilan birga yöqoladi.

### Turğan holat
Matn ekranda qotib turadi: drift ham, scale ham yöq.

## 5. Footage

- **Format:** 9:16, 25 fps.
- **Faqat A-roll:** bitta gapiruvçi, kameraga qarab gapiradi.
- **Harakat kadri:** gapiruvçi biror iş qiladi (masalan, qoğozni barabanga taşlaydi). Bu matnsiz ≈4 s davom etadigan "nafas oliş" kadri.
- **Kadrlaş:** örta plan (beldan yuqori), gapiruvçi markazda. Har sahna boşqa burçakdan olinadi: töğridan, pastdan, yondan yoki oldinda rekvizit bilan.
- **Lokatsiyalar** (hammasi brend ranglarida):
  - Mars sayyorasi tasvirlangan devor (qizil-pushti-binafşa koinot);
  - sariq-oq-kök geometrik koridor;
  - töq sariq Mars ekranlari.
- **Fokus:** sayoz DOF, fon kuçli xira, gapiruvçi tiniq.
- **Grading:** töyingan va yorqin, kontrast örtadan yuqori. Teri iliq, oq yuzalar biroz sovuq, qora kostyum töq kök-kulrang (matn uçun ideal fon).
- **Sahna uzunligi:** 3.2–5.2 s. Içida harakat kadri bor sahna uzunroq (≈11 s) bölişi mumkin.

## 6. Full screen grafika va fon

- Alohida full screen grafik sahna **yöq**, hamma grafika footage ustida turadi.
- "Full screen" hissini Mars studiyasi fonining özi beradi: video şu fonda oçiladi va şu fonda yopiladi (brend ramkasi).

## 7. Ötişlar

| # | Ötiş | Qanday işlaydi | Davomiyligi | Qaçon işlatiladi |
|---|---|---|---|---|
| 1 | **Oq çaqnaş** (asosiy) | Kadr 3–4 kadrda oqarib ketadi (overexposure), 2–3 kadr toza oq turadi, keyin yangi sahna 1–2 kadrda iliq sariq light leak bilan oçiladi | 8–10 kadr (≈0.35 s) | oddiy sahna almaşişi (7.4 s, 23.1 s, 32.5 s) |
| 2 | **Piksel va rangli çaqnaş** (kuçli) | Kadr ≈40–60 px bloklarga bölinadi, ustidan töq sariq, sariq va qizil light leak öynaydi, 2 kadr oq turadi, keyin yangi sahna bloklar tarqalib oçiladi | 10–12 kadr (≈0.45 s) | muhim burilişlarda: hook'dan asosiy qismga (3.8 s), raqamlar bölimidan oldin (28.3 s) |
| 3 | **Whip pan** | Kadr gorizontal kuçli motion blur bilan surilib almaşadi | ≈6 kadr | vaqtni "ötkazib yuboriş" uçun, bir marta (18.2 s) |

**Qoida:** ötiş doim nutqdagi pauzaga tuşadi. Ötişdan keyingi birinçi fraza har doim typewriter (B) uslubida çiqadi.

## 8. Grafik elementlar

- Grafikadan faqat beyj va plaşkalar işlatiladi:
  - burçaklari yumaloq (radius balandlikning ≈15–20%i);
  - ingiçka oq ramkasi va yengil soyasi bor.
- **Beyjdagi raqam bloki:** kvadratga yaqin, pill'dan biroz kattaroq, çapda turadi. Raqam katta, Bold, oq, ozgina gradient va soya bilan.
- Ikonka, strelka, emoji va progress bar **işlatilmaydi**.

## 9. Joylaşuv (9:16)

- Barça matn markazda, y ≈47–55% oralığida turadi. Yuz yoki qöl ustiga çiqmaydi, köksda qoladi.
- Kadrning yuqori 40% va pastki 25% qismi böş qoldiriladi: yuqorisi yuz uçun, pastki qismi Instagram tugmalari uçun.
- Alohida suv belgisi (watermark) yöq. Brend faqat oçilişdagi logoda (`mars°`) va fondagi narsalarda (devor, ekran, baraban) körinadi.

## 10. Ovoz

- Asosiysi nutq, fonda past ovozda musiqa.
- Ötiş va animatsiyalarda alohida SFX (whoosh, pop) topilmadi, ötişlar nutqdagi pauzaga tuşadi.
  ⚠ Bu xulosa avtomatik tahlildan olingan, quloq bilan tekşirib köriş kerak.

## 11. Ritm (namuna video böyiça)

- Davomiyligi ≈36 s.
- **Hook (0–3.8 s):** logo (0.3 s) → asosiy fakt ("Dekabr oyida") → katta raqam (500) → piksel çaqnaş ötişi.
- Sahna har 3–5 s da almaşadi.
- Matn bloki ekranda ≈1–2 s turadi, sözlar nutq bilan birga çiqadi.

### Namuna xronologiyasi
| Vaqt | Hodisa |
|---|---|
| 0.0 | `mars°` logo blur bilan pastdan çiqadi (Mars studiya fonida) |
| 1.2 | `Dekabr oyida`: A uslubi |
| 2.4 | `500` counter, tağida `coin yutib olişlari mumkin` |
| 3.8 | piksel çaqnaş ötişi |
| 4.1 | `Buning uçun…`: B uslubi |
| 7.4 | oq çaqnaş ötişi → `Tanlovda / ishtirok etiş uçun`: B uslubi |
| 9.0 | `[6] Dekabrgaça` beyji öngdan uçib keladi |
| 12.0 | `F.I.SH` → `ID raqam` plaşkalari pastdan çiqadi |
| 14–18 | harakat kadri, matnsiz |
| 18.2 | whip pan → `[28] Dekabr kuni` beyji çap-pastdan qiyşiq uçib keladi |
| 23.1 | oq çaqnaş → `Bordi-yu ğolib…`: B uslubi |
| 28.3 | piksel çaqnaş → `Ğoliblarning har biriga` |
| 29.6 | counter 0→500 `coindan` |
| 30.6 | qayta sanaş 500→6,000 `sovğa qilinadi` |
| 32.5 | oq çaqnaş → Mars studiyasi: `Şoşiling…`, `6-dekabr / oxirgi kun` (CTA) |

## 12. Qilma

- Ta'kid rangini doimiy matn rangi qilib işlatma. Qizil faqat typewriter izida, raqamda va beyjda bölişi mumkin.
- Matnga stroke yoki soya qöşma.
- Matnni yuz yoki qöl ustiga qöyma.
- Ekranga bir vaqtda ikkita matn blokini çiqarma.
- Grafikada boşqa rang (kök, yaşil) işlatma, bu ranglar faqat footage fonida bölişi mumkin.
- Oddiy cross-dissolve ötiş işlatma.

## Reference kadrlar (`reference/`)
- `umumiy_01..06.jpg`: butun video, har 0.5 s da bitta kadr
- `soz_blur_kirish.jpg`: A uslubi, kadrma-kadr
- `typewriter.jpg`: B uslubi
- `counter_0_500.jpg`, `counter_500_6000.jpg`: C uslubi
- `beyj_kirish.jpg`, `beyj_ketish.jpg`: D uslubi
- `otish_oq_chaqnash.jpg`, `otish_piksel_chaqnash.jpg`, `otish_whip.jpg`: ötişlar

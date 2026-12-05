---
name: reels-editor
description: Reels Editor. Xom (kesilmagan) videoni tayyor 9:16 Reels yoki reklama videosiga aylantiradi. Umumiy Reels montaj qoidalari (xavfsiz zonalar, kesiş, ritm, Hook / Body / CTA) va içidagi styles/ papkasidagi tanlangan stil böyiça işlaydi. "Şu videoni montaj qil", "Reels qilib ber", "<stil> stilida qil" deyilganda işlat.
---

# Reels Editor

**Vazifasi:** Reels montaj qiliş. Ikki narsaga tayanadi:
1. **Umumiy montaj qoidalari** (şu fayl, 1-bölim): har qanday Reels'ga tegişli, stilga boğliq emas.
2. **Stil** (`styles/<nom>/style.json` + `STYLE.md`): video qanday körinişi va harakatlanişi. Stillarni Style Creator yasaydi va şu papkaga soladi.

Umumiy tuzilma: repo ildizidagi `README.md`.

## Yagona tizim
Hamma narsa aniq qiymatlar bilan faylda yoziladi, dastur faqat şu fayllardan işlaydi:
- `style.json`: stilning **qonuni** (HEX rang, px ölçam, soniya, cubic-bezier easing). `STYLE.md` odam uçun tuşuntiriş. Zid kelsa `style.json` yutadi.
- `sinovlar/<video>/timeline.json`: bitta videoning **montaj rejasi** (bölaklar, kadrlar, matn, raqam, beyj, ötişlar).
- `exporters/`: timeline + stil → tayyor natija. Har dastur uçun alohida, natija bir xil:
  - `python/render.py` → mp4;
  - `after_effects/build_jsx.py` → AE skripti (`.jsx`);
  - keyin: Premiere va boşqalar.

## Fayllar
```
reels-editor/
  SKILL.md                  # şu fayl: umumiy qoidalar va ish jarayoni
  schema/
    style.schema.json       # style.json formati (video-style/1)
    timeline.schema.json    # timeline.json formati (video-timeline/1)
  styles/
    README.md               # stillar röyxati
    <nom>/style.json        # stil qiymatlari (qonun)
    <nom>/STYLE.md          # stil tuşuntirişi (standart kodlari A–K)
  motion/
    fullscreen/MOTION.md    # full screen motion qoidalari va röyxati (stildan alohida)
    fullscreen/<tur>/<nom>/ # motion.json + MOTION.md + reference/
  exporters/
    stylelib.py             # stil/timeline yuklaş, tekşiriş, brend slot'lari, easing
    python/render.py        # mp4 render (ffmpeg + PIL)
    python/preview.py       # tanlangan soniyalardan kontakt varaq
    python/detect.py        # yuz va qöllarni topadi -> objects.json
    after_effects/          # build_jsx.py + runtime.jsx + README.md
```
Videolar rejasi repo ildizida: `sinovlar/<video>/timeline.json`, `transcript.json`, `ae/`.

## 0. Montajdan oldin tekşiruv (buzilmaydi)
Birinçi montaj qilişdan oldin, har yangi videoda, şu tekşiruv töliq qilinadi. Usiz `timeline.json` yozilmaydi va render qilinmaydi.

1. **Qoidalarni qayta öqi.** Şu faylning 1-bölimini (umumiy qoidalar) va tanlangan stilning `style.json` + `STYLE.md` ini boşidan oxirigaça öqi. Ayniqsa "buzilmaydi" deb belgilanganlarni.
2. **Xavfsiz zonani belgila.** Video turi (organik yoki reklama) böyiça 1.2 dagi çegaralarni ol. Yozuvlar uçun ruxsat etilgan soha: çap = öng (1.3).
3. **Asosiy obyektni aniqla.** Har kadrda (har kesişdan keyin) yuz, qöllar va mahsulot qayerda turadi: `python/detect.py` bilan, mahsulotni kontakt varaqdan körib `shots[].protect` ga yoz (2.4).
4. **Yozuv joyini oldindan tanla.** Har kadr uçun yozuv qayerga tuşişini aniqla: xavfsiz zona içida va asosiy obyektni yopmaydigan böş soha (stil joyi, past yoki tepa). Böş soha yöq bölsa, avval crop'ni özgartir (1.5).
5. **Öqiş vaqtini reja qil.** Har subtitr gap tugagaç kamida 1 s turişi kerak (1.4). Yozuvlar ketma-ket zič bölsa, buni oldindan bil.
6. **Foydalanuvçidan söra (buzilmaydi)** [foydalanuvçi qarori, 2026-12-05]: har yangi montajdan oldin, hatto şu video uçun repoda tayyor reja (masalan `sinovlar/reels5`) bölsa ham, quyidagi savollar **bitta xabarda, raqamlangan röyxat bölib** beriladi. Javob kelmaguncha `timeline.json` yozilmaydi, `.jsx` yasalmaydi, render qilinmaydi. Tayyor reja bölsa, birinçi savol: "Eski rejani işlataymi yoki qaytadan qilaymi?". Foydalanuvçi faqat aniq javob bermagan bandda standart qiymat olinadi ("özing hal qil" desa, hammasida).
   **Qanday söraladi** [foydalanuvçi qarori, 2026-12-05]: savollar `AskUserQuestion` vositasi bilan, tanlaş tugmalari bölib beriladi. Har savolda 2–4 ta aniq variant (masalan "Yangi alifbo: Ö'SIŞ" / "Eski alifbo: O‘SISH"), tavsiya qilinganining nomi oxirida "(Tavsiya)". Foydalanuvçi variantni bosadi yoki "Other" ga öz javobini yozadi. Bitta çaqiruvga köpi bilan 4 ta savol sığadi, şuning uçun 10 ta savol 3 ta çaqiruvda: (1–4), (5–8), (9–10 + kerak bölsa eski reja savoli). Variant matnida aniq qiymat körsatiladi: rang HEX va nomi bilan, Hook uçun taklif qilingan matn bilan, motion uçun gap va vaqti bilan. `AskUserQuestion` bölmasa, xuddi şu savol va variantlar raqamlangan röyxat bölib bitta xabarda beriladi (a, b, c...).
   1. **Alifbo** [juda muhim]: ekrandagi yozuvlar yangi özbek lotin alifbosidami (ö, ğ, ş, ç: "Ö'SIŞ", "köp") yoki eskisidami (o‘, g‘, sh, ch: "O‘SISH", "ko‘p")? Hamma matnga tegişli. Standart yöq: har safar söra.
   2. **Ranglar:** asosiy rang (katta sözlar, ta'kid), matn rangi va fon (tablo, plaşka) rangi qanday bölsin; brend rangi bormi? Stildagi ranglarni namuna qilib körsat (HEX va nomi bilan).
   3. **Hook:** video qanday boşlansin:
      - a) alohida **Hook tablosi** (`hook_card`: töq tablo, katta harfli qisqa matn, pastdan çiqib suzib turadi);
      - b) **oddiy yozuvlar** bilan (birinçi gapdan subtitr, katta kalit söz bölişi mumkin).

      a) bölsa, matnini taklif qil (savolning yoki yangilikning qisqa varianti).
   4. **Sözlar qanday çiqsin:** typewriter, siljib to'planiş (gather) yoki ikkalasi navbatma-navbat; kiriş vaqti (masalan 1 s yoki 2 s, `subtitle.enter_total`).
   5. **Subtitr:** kalit söz katta + qisqa izoh (aralaş, 1.4) yoki söz-söz töliq gap.
   6. **Matn joyi va ölçami:** past, örta yoki tepa.
   7. **Video turi:** organik Reels yoki reklama.
   8. **Ötiş:** kerakmi (standart: yöq, oddiy kesiş).
   9. **Full screen motion** (1.9): bölsinmi; nečta; qanday körinişda (reference bölsa söra); qaysi gaplarga. Foydalanuvçi gaplarni aytsa, aynan öşalarga qöy. Aytmasa, 1–3 ta kuçli gapni vaqti bilan taklif qil va tasdiqlat.
   10. **CTA:** oxirida nima çiqsin.

   Javoblarni `timeline.json` dagi `style_overrides` va `notes` ga yoz.
7. **Qisqa hisobot.** Montajni boşlaşdan oldin özing uçun (sörasa, foydalanuvçiga ham) yoz: xavfsiz zona qiymatlari, har kadrdagi asosiy obyekt, har kadr uçun tanlangan yozuv zonasi, muammoli kadrlar va yeçimi.

Render paytida kod (`enforce_rules`) şu qoidalarni yana bir bor tekşiradi. `[qoida] XATO` çiqsa, video tayyor hisoblanmaydi: sababini tuzat yoki foydalanuvçiga ayt. Lekin kod tekşiruvi şu 0-bölimning örnini bosmaydi, montajga tekşiruvdan keyin kiriladi.

---

## Qoidalar ustuvorligi
1. Foydalanuvçining hozirgi gapi.
2. Umumiy montaj qoidalarining "buzilmaydi" deb belgilanganlari (xavfsiz zona, simmetrik çetlar, bitta matn bloki, öqişga ulguriş, asosiy obyektni yopmaslik).
3. Stil (`STYLE.md`).
4. Umumiy montaj qoidalarining qolgani (boşlanğiç qiymatlar).

Stil va umumiy qoida zid kelsa, stil yutadi, faqat "buzilmaydi" qoidalari bundan mustasno.

---

## 1. Umumiy montaj qoidalari

### 1.1. Format
1080×1920 (9:16), 30 fps (motion köp bölsa 60), H.264 CRF ≈18, AAC 192k.

### 1.2. Xavfsiz zonalar (buzilmaydi)
Instagram interfeysi kadrning çetlarini yopadi. Manbalarda raqamlar har xil, şuning uçun ehtiyotkor qiymatlar olingan:
- **Organik Reels:** tepa ≈ 220 px, past ≈ 350 px, yon tomonlar ≈ 120 px.
- **Reklama (Meta tavsiyasi):** tepa 14% (≈ 270 px), past 35% (≈ 670 px), yon tomonlar 6% (≈ 65 px).
- Muhim matn, raqam va CTA şu zonadan içkarida böladi.

### 1.3. Simmetrik çetlar (buzilmaydi)
- Öngdan qança böş joy (margin, padding) qolsa, çapdan ham xuddi şunça qoladi.
- Qaysi tomon kattaroq talab qilsa, ikkala tomonga şu kattasi qöyiladi.
- Plaşka va beyj içidagi padding'ga ham tegişli.
- Ataylab assimetrik kompozitsiya faqat stil buni aniq yozgan bölsa.

### 1.4. Matn
- Ekranda bir vaqtda **bitta matn bloki** (buzilmaydi).
- Blok 1–2 qator, qatorda 1–4 söz. Hook matni köpi bilan 6–7 söz.
- **Öqişga ulguriş (buzilmaydi):** matn odam öqib ulguradigan darajada turadi.
  - Matn töliq çiqib bölgan paytdan boşlab kamida **öqiş vaqti** turadi: belgilar soni ÷ 15 (taxminan 3 söz/s), lekin kamida 1.5 s.
  - Gapiruvçi oxirgi sözni aytib bölgandan keyin ham matn yana **1–2 s** turadi. Gap tugadi deb matn darhol yöqolmaydi.
  - Yangi blok kelsa, eskisi ketadi (bir vaqtda bitta blok). Lekin eskisi öqiş vaqtini ötamagan bölsa, yangi blok bir oz keçiktiriladi yoki eski blok qisqartirilmasdan qoladi.
  - Gap juda tez bölsa, ekranga kamroq söz çiqariladi (faqat kalit ibora), lekin matn tez yöqolmaydi.
- **Kalit söz katta** [foydalanuvçi qarori, 2026-12-04]: har bir sözni aynan yoziş şart emas. Har gapdan muhim sözni (masalan "Biz Kapitalbank bilan hamkorlikni boşladik" → **HAMKORLIK**) katta qilib çiqar, videoning örtasida ham. Timeline'da `"key": true`: 1-qator 1–2 söz, katta, qalin, katta harfda (stil C4, `subtitle.key`); 2-qator qisqa izoh (2–4 söz, ma'noni saqlab qayta aytiş mumkin). Hammasi katta qilinmaydi: faqat eng muhim 4–5 joy; qolganida töliq gap yoki uning ma'nosi oddiy subtitrda (aralaş). Katta söz raqam rangida, 2-qator bilan bir xil enda va unga yaqin turadi (stil C4).
- Oldingi qoida (2026-12-03, faqat foydalanuvçi "söz-söz yoz" desa işlaydi):  bitta kontekstli 5–6 sözlik gap töliq çiqadi, qanday aytilgan bölsa şunday (masalan "Biz bankka hisob-kitobimizni topshiryapmiz", "Hisobotni topshirsak" emas). Faqat gap uzun bölsa (taxminan 7+ söz yoki ekranga sığmasa) qisqartiriladi yoki bir neça chunkka bölinadi; bölganda har chunk özi tuşunarli gap bölsin. ASR xato yozgan sözlarni tuzat, lekin ma'noni özgartirma; noaniq joyni foydalanuvçiga ayt.
- **Töliq gap öqiliş vaqti** [foydalanuvçi qarori, 2026-12-03]: gapning hamma sözi ekranda kamida 1.0 s töliq turishi kerak, keyin blok ketadi. Aks holda oxirgi sözlar çiqib ulgurmay yöqoladi va tomoşabin öqiy olmaydi. Kod typewriter'ni tezlaştiradi (`pace_max_rate` gaça), blur stagger'ni qisqartiradi (`stagger_min` gaça). Baribir sığmasa, `[qoida] XATO ... töliq gap faqat X s turadi` çiqadi: bu gap şu vaqtga uzun, uni qisqartir (ma'nosi qolsin) yoki qöşni chunk bilan birlaştir.
- Element söz aytilgan kadrda yoki 2–3 kadr oldinroq çiqadi.
- **Kiriş vaqti qat'iy** [foydalanuvçi qarori, 2026-12-05]: yozuvning kiriş animatsiyasi gapiruvçining tezligiga boğliq emas. Butun gap belgilangan vaqtda çiqib böladi (`subtitle.enter_total`, masalan 1 s yoki 2 s): typewriter tezligi va siljib to'planiş oralığı şunga qarab hisoblanadi. Aks holda sekin gapda yozuv 5 s çozilib, tez gapda juda tez çiqib, galati körinadi. Pastdagi "chunk" qoidasi faqat `enter_total` yöq bölsa işlaydi.
- **Gap (chunk) böyiça çiqiş** [foydalanuvçi qarori, 2026-12-03]: subtitr gapi (chunk) boşlanişi bilan çiqa boşlaydi. Sözlar har biri özi aytilişini kutmaydi: typewriter butun gapni bir tekis yozadi (oxirgi söz aytilganda tugaydi), blur bilan çiqadigan sözlar gap boşidan ketma-ket (stagger) oqib keladi. Kod: `render.subtitle_pace`, qiymatlar stilning `style.json` ida (`pace`).
- Yangi blok boşlanganda eski blokning çiqişi tugagan bölişi kerak: ikki yozuv ustma-ust körinmaydi. Kod buni avtomatik tuzatadi (eski blok oxirini surib).
- Matn yuzni, oğizni va mikrofonni yopmaydi.
- Matn har kadrda öqilişi kerak. Öqilmasa, stilning B7 yeçimi işlatiladi.
- **Blur va soya çeti kesilmaydi (buzilmaydi):** söz kirişda yoki çiqişda blur bölganda, soya yoki glow bölganda, uning yumşoq çeti heç qaçon to'rtburçak bölib kesilmaydi, söz qutiga solingandek körinmaydi. Kod buni tekşiradi (`check_edges`): har element eng kuçli blur bilan çizilib, rasm çeti şaffofligi ölçanadi.

### 1.5. Asosiy obyektni yopmaslik (buzilmaydi)
- Har kadrda **asosiy obyekt** aniqlanadi: gapiruvçining yuzi va qölları, reklama qilinayotgan mahsulot (masalan, naushnik, telefon, kiyim), ekrandagi muhim narsa.
- Matn, raqam, narx, ikonka, beyj va strelka asosiy obyekt ustiga **heç qaçon** tuşmaydi. Ular obyektning **tepasiga, pastiga yoki yoniga** qöyiladi.
- Mahsulot haqidagi yozuv (narx, nomi, xususiyati) mahsulotga yaqin turadi, lekin uni yopmaydi. Kerak bölsa, ingiçka çiziq yoki strelka bilan mahsulotga ulanadi.
- Obyekt kadrda siljisa, matn ham unga qarab joyini özgartiradi yoki obyekt böş joy qoldirgan tomonga qöyiladi.
- Joy topilmasa (obyekt kadrni töliq egallagan), kadr kiçraytiriladi yoki zoom-out qilinadi, matn obyekt ustiga qöyilmaydi.
- Xavfsiz zona va simmetrik çetlar qoidasi bu yerda ham işlaydi.

### 1.6. Kesiş va ritm
- "Ee", takror, uzun pauza va xato boşlangan gaplar kesiladi. Gapning ma'nosi özgarmaydi.
- Taxminan har 2–4 s da ekranda nimadir özgaradi: kesiş, punch-in zoom, matn yoki grafika. ⚠ Tajriba qoidasi.
- Oddiy kesiş ötişsiz (jump cut). Ötiş faqat ma'no özgarganda (stilning D-bölimi).
- Bir neçta odam bölsa, kadr gapirayotgan odamga qaratiladi.

### 1.7. Tuzilma: Hook / Body / CTA
- **Hook (0 – ~3 s):**
  - Meta 3 soniyalik körişni sanaydi, şuning uçun Hook 3 s içida tugaydi.
  - 0-kadrdanoq matn va harakat bor, böş yoki sekin boşlanadigan kadr yöq. Birinçi kadr muqova sifatida ham işlaydi.
  - Eng kuçli gap yoki natija Hook'ga olinadi. Videoning örtasidan olinsa, foydalanuvçiga aytiladi.
- **Body:** asosiy fikrlar. Gapdagi har vaziyat uçun stilning H-jadvali qöllanadi (raqam → C5, röyxat → C8 va hokazo).
- **CTA (oxirgi ~3–5 s):**
  - Faqat bitta harakat söraladi.
  - Organik videoda: obuna, komment yoki saqlaş.
  - Reklamada: "pastdagi tugmani bosing". Strelka xavfsiz zonada turib, pastga qarab harakatlanadi.
  - Oxirgi kadr matn töliq öqilgandan keyin yana 1.5–2 s turadi.

### 1.8. Ovoz
- Nutq asosiy. Musiqa nutq ostida taxminan −18…−24 dB.
- SFX stilning F2 jadvali böyiça. Stilda SFX bölmasa, qöşilmaydi.

---

### 1.9. Full screen motion [foydalanuvçi qarori, 2026-12-03]
- Full screen motion: kadrni butunlay yopadigan qisqa motion grafika (masalan, gapdagi fikr yoki raqamni körsatadigan animatsiya). Nutq (ovoz) davom etadi, video ostida qoladi.
- Montajdan oldin söraladi (0-bölim, 6-qadam): bölsinmi, nečta, qanday, qaysi gaplarga. Foydalanuvçi aytgan gaplarga aynan qöyiladi.
- Standart soni: foydalanuvçi aytmasa 1–3 ta, bir-biriga yaqin emas (orasida kamida ≈8 s).
- Davomiyligi qat'iy emas: 1, 2, 3, 5, 6 s yoki gap qança davom etsa, şunça böladi. Gap boşlanişi bilan çiqadi, gap tugagaç ketadi. Hook'ning birinçi 1.5 s ida qöyilmaydi: tomoşabin avval odamni körişi kerak.
- Full screen payti subtitr, badge va boşqa yozuvlar çiqmaydi (ikki blok ustma-ust bölmaydi); motion içidagi matn ham xavfsiz zona va simmetrik çet qoidalariga böysunadi.
- Ko'rinişi stilning ranglari va şriftida; aniq körinişi foydalanuvçining reference'i böyiça.
- Motion'lar va ularning qoidalari stildan alohida: `motion/fullscreen/MOTION.md`. Faqat biror narsani tasvirlaş uçun va B-roll yöq joyga qöyiladi; işlatilganda tanlangan stilga moslanadi.

## 2. Ish jarayoni

Har bir video 0-bölimdagi tekşiruvdan boşlanadi.

### 2.1. Kiriş
- Videoni alohida papkaga qöy, `ffprobe` bilan pasportini yoz.
- Söra (aytilmagan bölsa): stil (`styles/README.md` dan), video turi (organik / reklama), CTA nima, brend slot'lari (ta'kid rangi, şrift, logo).
- Stil yöq bölsa, avval Style Creator bilan stil yasaşni taklif qil.
- Kadrni kör: oynadagidek teskari emasmi (`hflip`), nechta odam bor.

### 2.2. Stilni öqi
`styles/<nom>/style.json` (aniq qiymatlar) va `STYLE.md` ni töliq öqi. Ayniqsa B (tokenlar), C (komponentlar), D (ötişlar), H (vaziyat → yeçim) va I (CTA).

### 2.3. Nutqni yozib ol
- Whisper large-v3, `beam_size=5`, `condition_on_previous_text=False`, `initial_prompt` siz. Söz-söz vaqt olinadi.
- Özbekça ASR xato qiladi: matnni ma'noga qarab qölda tikla. Aniq bölmagan ismlar va brend nomlari ekranga çiqmaydi, oxirida röyxati foydalanuvçiga aytiladi.

### 2.4. Kim gapiryapti va asosiy obyekt qayerda
- Har odamning yuz joyini top. Gapirayotganini oğiz atrofidagi kadrlar farqidan aniqla, vaqt oraliqlarini yoz.
- Yuz va qöllarni model topadi: `python3 python/detect.py <timeline.json>` (MediaPipe, sekundiga 5 kadr, crop qilingan kadrda). Natija `objects.json`, timeline'da `"objects": "objects.json"`. Mahsulot kabi boşqa obyektlarni `shots[].protect` ga qölda yoz.
- Crop'ni özgartirsang, `detect.py` ni qayta yurgiz (qutilar crop qilingan kadrda ölçanadi).
- Umumiy kadrda yozuvga böş joy qolmasa (qöllar butun pastni egallaydi), odamni pastroq crop qil (`fy`), şunda boşining tepasida joy oçiladi.

### 2.5. Ssenariy
Hook, Body va CTA ga böl. Har kalit ibora uçun H-jadvaldan vaziyatni top va qaysi komponent çiqişini belgila.

### 2.6. Montaj rejasi (`sinovlar/<video>/timeline.json`)
Format: `schema/timeline.schema.json`. Namuna: `sinovlar/reels5/timeline.json`.
- `sources`, `clips`: manba fayllar va qoldiriladigan bölaklar;
- `shots`: har kesişdagi kadr (crop, zoom, umumiy kadr), öqiliş (`readability`: soya, scrim) va yopilmaydigan obyektlar (`protect`);
- `events`: subtitle, number, badge, pill, söz vaqtiga boğlangan;
- `transitions`: ötişlar (stil D);
- `brand`: brend rangi, şrifti, logosi;
- `style_overrides`: faqat şu video uçun stil qiymatini almaştiriş, sababi `notes` da.

Stil qiymatlarini timeline'ga köçirma: timeline faqat "nima, qaçon, qayerda" ni aytadi, "qanday körinadi" stilda.

### 2.7. Render
**Bitta yöl (buzilmaydi):** foydalanuvçiga körsatiladigan har kadr va har video `.jsx` dan çiqadi: `build_jsx.py` → `.jsx` → `emulate.py`. Şunda men körsatgan narsa va foydalanuvçining After Effects'ida oçiladigan skript bir xil. `python/render.py` faqat ölçov va qoidalar (layout, `enforce_rules`) uçun işlatiladi, uning çiziş qismi foydalanuvçiga körsatiş uçun işlatilmaydi.

```bash
python3 after_effects/build_jsx.py <timeline.json> <video>.jsx
python3 after_effects/emulate.py <video>.jsx <sheet.jpg> 2.5 14.6 33.5    # kadrlar
python3 after_effects/emulate.py <video>.jsx <video>.mp4                  # töliq video
```

Hammasi `exporters/` dan işga tuşadi:
- Qoidalarni tez tekşiriş (faqat özing uçun): `python3 python/preview.py <timeline.json> <sheet.jpg> 1.0 4.8 12.5 ...`
- Eski Python render (faqat solişiriş uçun): `python3 python/render.py <timeline.json> <out.mp4>`
- After Effects: `python3 after_effects/build_jsx.py <timeline.json> <out.jsx> --source main=<foydalanuvçi kompyuteridagi yöl>` (batafsil: `after_effects/README.md`).
- **AE skriptini berişdan oldin (buzilmaydi):** `python3 after_effects/emulate.py <out.jsx> <sheet.jpg> <soniyalar>` bilan AE ma'lumotining özidan kontakt varaq çiqar va xuddi şu soniyalardagi `python/preview.py` varaği bilan yonma-yon solişir. Emulyator `XATO` bersa yoki kadrlar farq qilsa, `.jsx` berilmaydi.
- Timeline va stil yuklanganda JSON Schema bilan tekşiriladi (`jsonschema` örnatilgan bölsa).
- **Qoidalar kodda majburiy** (`render.py`: `enforce_rules`, `place_by_shot`). Ikkala eksportçi ham yuklaşda şularni qöllaydi va `[qoida]` qatorlarini çiqaradi:
  - 1.2 + 1.3: qator xavfsiz zonaga sığmasa, şrifti kiçraytiriladi (markazda, çap = öng); element xavfsiz zonadan çiqsa, içkariga suriladi;
  - 1.5: har kadr (shot) uçun bitta zona tanlanadi: `stil` (stildagi joy), `past` yoki `tepa`. Qaysi birida yuz va qöllar eng kam yopilsa, kadrdagi barça yozuvlar şu yerda turadi (sakramaydi). Yuzni yopiş qöldan 10 barobar yomon hisoblanadi;
  - 1.4: subtitr oxirgi sözdan keyin kamida 1 s turadi, agar keyingi yozuv boşlanmasa;
  - `XATO` qatori: qoida buzilib qoldi (masalan, kadrda böş zona yöq). Uni crop yoki timeline bilan tuzat, foydalanuvçiga ayt.
- Yangi stil yoki yangi komponent kerak bölsa: avval `style.json` va sxemaga qöş, keyin har eksportçiga. Bir eksportçida bor, boşqasida yöq narsa qilinmaydi.

### 2.8. Tekşiruv
Har 2–3 soniyadan kadr olib kontakt varaq qil. Tekşir:
- matn öqiladimi, öqib ulgurişga yetarli turadimi;
- blur, soya va glow çeti kesilmaganmi (kiriş va ketiş kadrlarini kattalaştirib kör);
- yuz, qöl yoki mahsulotni yopmaydimi;
- xavfsiz zonada va çetlar simmetrikmi;
- imlo töğrimi;
- ovoz va matn sinxronmi;
- stilga mosmi.

Xato bölsa, `timeline.json` ni tuzatib qayta render qil. Xato stilga tegişli bölsa (har videoda takrorlanadi), `style.json` va `STYLE.md` ni tuzat.

### 2.9. Topşiriş
- Videoni `output/` ga qöy (git'ga kirmaydi) va foydalanuvçiga yubor.
- **Sinov videolari** 1080p, 5 Mbps (AAC 128k) qilib yuboriladi, şunda yuklab oliş oson böladi: `ffmpeg -i in.mp4 -c:v libx264 -preset slow -b:v 5M -maxrate 5M -bufsize 10M -c:a aac -b:a 128k -movflags +faststart out.mp4`. Yakuniy video CRF 18 da qoladi.
- Hisobot ber:
  - qaysi stil işlatildi;
  - aniq bölmagan matnlar;
  - stildan çetlanişlar va sababi;
  - işlatilmagan narsalar.
- MEMORY.md ga qisqa yozuv, commit va push.

---

## Qilma
- Stilda yöq rang, şrift yoki animatsiyani qöşma. Kerak bölsa, avval söra.
- ASR'ning noaniq matnini tekşirmasdan ekranga çiqarma.
- Gapning ma'nosini özgartiradigan kesiş qilma.
- Kadrlarni körmasdan videoni "tayyor" dema.

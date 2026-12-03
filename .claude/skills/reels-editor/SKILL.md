---
name: reels-editor
description: Reels Editor. Xom (kesilmagan) videoni tayyor 9:16 Reels yoki reklama videosiga aylantiradi. Umumiy Reels montaj qoidalari (xavfsiz zonalar, kesiş, ritm, Hook / Body / CTA) va içidagi styles/ papkasidagi tanlangan stil böyiça işlaydi. "Şu videoni montaj qil", "Reels qilib ber", "<stil> stilida qil" deyilganda işlat.
---

# Reels Editor

**Vazifasi:** Reels montaj qiliş. Ikki narsaga tayanadi:
1. **Umumiy montaj qoidalari** (şu fayl, 1-bölim): har qanday Reels'ga tegişli, stilga boğliq emas.
2. **Stil** (`styles/<nom>/STYLE.md`): video qanday körinişi va harakatlanişi. Stillarni Style Creator yasaydi va şu papkaga soladi.

Umumiy tuzilma: repo ildizidagi `README.md`.

## Fayllar
```
reels-editor/
  SKILL.md            # şu fayl: umumiy qoidalar va ish jarayoni
  styles/
    README.md         # stillar röyxati
    <nom>/STYLE.md    # har stil (standart kodlari A–K bilan)
  engine/
    mars_render.py    # render dvigateli (ffmpeg + Python/PIL)
    vektor_cfg.py     # namuna montaj rejasi (config)
```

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
- Faqat kalit iboralar çiqadi, har söz emas.
- Element söz aytilgan kadrda yoki 2–3 kadr oldinroq çiqadi.
- Matn yuzni, oğizni va mikrofonni yopmaydi.
- Matn har kadrda öqilişi kerak. Öqilmasa, stilning B7 yeçimi işlatiladi.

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

## 2. Ish jarayoni

### 2.1. Kiriş
- Videoni alohida papkaga qöy, `ffprobe` bilan pasportini yoz.
- Söra (aytilmagan bölsa): stil (`styles/README.md` dan), video turi (organik / reklama), CTA nima, brend slot'lari (ta'kid rangi, şrift, logo).
- Stil yöq bölsa, avval Style Creator bilan stil yasaşni taklif qil.
- Kadrni kör: oynadagidek teskari emasmi (`hflip`), nechta odam bor.

### 2.2. Stilni öqi
`styles/<nom>/STYLE.md` ni töliq öqi. Ayniqsa B (tokenlar), C (komponentlar), D (ötişlar), H (vaziyat → yeçim) va I (CTA).

### 2.3. Nutqni yozib ol
- Whisper large-v3, `beam_size=5`, `condition_on_previous_text=False`, `initial_prompt` siz. Söz-söz vaqt olinadi.
- Özbekça ASR xato qiladi: matnni ma'noga qarab qölda tikla. Aniq bölmagan ismlar va brend nomlari ekranga çiqmaydi, oxirida röyxati foydalanuvçiga aytiladi.

### 2.4. Kim gapiryapti va asosiy obyekt qayerda
- Har odamning yuz joyini top. Gapirayotganini oğiz atrofidagi kadrlar farqidan aniqla, vaqt oraliqlarini yoz.
- Har kesişda asosiy obyekt (yuz, qöllar, mahsulot) qaysi sohada turganini aniqla (bounding box, px@1080). Kontakt varaqdan körib, kerak bölsa yuz yoki obyekt aniqlaş modeli bilan.
- Har matn va grafika elementi uçun joyni şu böş sohalardan tanla (1.5).

### 2.5. Ssenariy
Hook, Body va CTA ga böl. Har kalit ibora uçun H-jadvaldan vaziyatni top va qaysi komponent çiqişini belgila.

### 2.6. Montaj rejasi (config JSON)
- `ranges`: qoldiriladigan bölaklar;
- `shots`: har kesişdagi kadr (kimga crop, zoom, umumiy kadr);
- `transitions`: ötişlar (stil D);
- `events`: matn, raqam, beyj va CTA, söz vaqtiga boğlangan.

### 2.7. Render
- `engine/mars_render.py <cfg.json> <out.mp4>`.
- ⚠ Dvigatelda şrift yöli (`FONT`) va Mars ranglari qattiq yozilgan. Boşqa stilda ularni `STYLE.md` tokenlaridan olib, dvigatelni moslaş kerak.
- Avval 3–5 ta muhim paytdan still kadr render qilib kör, keyin töliq render qil.

### 2.8. Tekşiruv
Har 2–3 soniyadan kadr olib kontakt varaq qil. Tekşir:
- matn öqiladimi, öqib ulgurişga yetarli turadimi;
- yuz, qöl yoki mahsulotni yopmaydimi;
- xavfsiz zonada va çetlar simmetrikmi;
- imlo töğrimi;
- ovoz va matn sinxronmi;
- stilga mosmi.

Xato bölsa, config'ni tuzatib qayta render qil.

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

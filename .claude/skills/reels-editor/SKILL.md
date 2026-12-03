---
name: reels-editor
description: Reels Editor. Xom (kesilmagan) videoni tanlangan stil böyiça tayyor 9:16 Reels yoki reklama videosiga aylantiradi: nutqni yozib oladi, Hook / Body / CTA ga böladi, ekranga çiqadigan matnni tanlaydi, kesadi, grafika qöşadi va render qiladi. "Şu videoni montaj qil", "Reels qilib ber", "<stil> stilida qil" deyilganda işlat.
---

# Reels Editor

Style Creator stil **yasaydi**, Reels Editor esa stilni **qöllaydi**. Kiriş: xom video va stil nomi. Çiqiş: tayyor `.mp4` (1080×1920, 30 fps).

Stillar `.claude/skills/<stil>/SKILL.md` da turadi. Stil aytilmasa, foydalanuvçidan söra. Stil bölmasa, avval Style Creator bilan stil yasaşni taklif qil.

---

## 1-qadam. Kiriş va pasport
- Videoni alohida papkaga qöy, `ffprobe` bilan ölçam, fps, davomiylik va audioni yoz.
- Söra (aytilmagan bölsa): stil, video turi (organik yoki reklama), CTA nima (obuna, komment, tugma, sayt), brend slot'lari (ta'kid rangi, şrift, logo).
- Kadrni kör: oynadagidek teskari emasmi (yozuvlar teskari bölsa, `hflip`), nechta odam bor, ular qayerda turibdi.

## 2-qadam. Nutqni yozib ol
- Whisper (large-v3, `beam_size=5`, `condition_on_previous_text=False`, `initial_prompt` siz) bilan söz-söz vaqt belgilari olinadi.
- Özbekça ASR xato qiladi. Matnni ma'noga qarab qölda tikla. Aniq bölmagan sözlarni (ismlar, brend nomlari, atamalar) röyxatga yoz va oxirida foydalanuvçiga ayt.
- Ismlar va brend nomlari aniq bölmasa, ekranga çiqarma.

## 3-qadam. Kim gapiryapti
Bir neçta odam bölsa, har birining yuz joyini (cx, köz balandligi) top. Kim gapirayotganini oğiz atrofidagi kadrlar farqidan (yoki ovozdan) aniqla va vaqt oraliqlarini yoz.

## 4-qadam. Ssenariy: Hook / Body / CTA
- **Hook (0–3 s):** eng kuçli gap yoki natija. Kerak bölsa, videoning örtasidan olib boşiga qöyiş mumkin, lekin buni foydalanuvçiga ayt.
- **Body:** asosiy fikrlar ketma-ketligi. Takrorlar, "ee", uzun pauzalar va xato boşlangan gaplarni kes.
- **CTA:** stilning organik yoki reklama varianti.
- Ekranga çiqadigan **kalit iboralarni** tanla: har söz emas. Qator 1–4 söz, blok 1–2 qator, öqiş ≈3 söz/s.
- Raqam aytilsa, counter yoki raqam komponenti, röyxat bölsa beyj yoki plaşka işlatiladi (stil qoidasiga qarab).

## 5-qadam. Montaj rejasi (config)
JSON config yoziladi, keyin render qilinadi. Unda:
- `ranges`: qoldiriladigan bölaklar (kesişlardan keyin);
- `shots`: har kesişdagi kadr (kimga crop, zoom, umumiy kadr);
- `transitions`: ötişlar (stilning ötiş qoidalari böyiça);
- `events`: matn, raqam, beyj va CTA elementlari, söz vaqtiga boğlangan.

Qoidalar:
- Punch-in zoom va kesiş taxminan har 2–4 s da (stil ritmi böyiça).
- Matn gapiruvçi yuzini, oğzini va mikrofonni yopmaydi.
- Hamma narsa xavfsiz zonada, çap va öng çetlar bir xil.
- Element söz aytilgan kadrda yoki 2–3 kadr oldinroq çiqadi.

## 6-qadam. Render
- Asos: `arxiv/mars/engine/mars_render.py` (ffmpeg dekod → Python/PIL kompozit → ffmpeg libx264, CRF 18, AAC 192k). Namuna config: `arxiv/mars/engine/vektor_cfg.py`.
- ⚠ Dvigatelda şrift yöli (`FONT`) va Mars ranglari qattiq yozilgan. Yangi stilda ularni stil tokenlaridan ol.
- Avval 3–5 ta muhim paytdan **still kadr** render qilib kör, keyin töliq render qil.

## 7-qadam. Tekşiruv
- Har 2–3 soniyadan kadr olib kontakt varaq qil: matn, raqam, beyj, ötişlar, CTA.
- Tekşir: matn öqiladimi (kontrast), yuzni yopmaydimi, xavfsiz zonadami, çetlar simmetrikmi, imlo tög'rimi, ovoz va matn sinxronmi.
- Xato bölsa, config'ni tuzatib qayta render qil.

## 8-qadam. Topşiriş
- Videoni `output/` papkasiga qöy (u git'ga kirmaydi) va foydalanuvçiga yubor.
- Qisqa hisobot ber:
  - qaysi stil qöllandi;
  - aniq bölmagan matnlar (ismlar, brend nomi);
  - stildan çetlanişlar va sababi (masalan, oq kiyimda matnga soya);
  - işlatilmagan narsalar (masalan, raqam aytilmagani uçun counter yöq).
- MEMORY.md ga qisqa yozuv qöş, commit va push qil.

---

## Qilma
- Stilda yöq rang, şrift yoki animatsiyani qöşma. Kerak bölsa, avval söra.
- ASR'ning noaniq matnini tekşirmasdan ekranga çiqarma.
- Gapning ma'nosini özgartiradigan kesiş qilma.
- Ekranda bir vaqtda ikki matn bloki qoldirma.
- Kadrlarni körmasdan videoni "tayyor" dema.

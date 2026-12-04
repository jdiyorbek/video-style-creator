---
name: style-creator
description: Style Creator. Yangi video stil yasaydi va uni Reels Editor içiga (.claude/skills/reels-editor/styles/<nom>/) soladi. Namuna video yoki foydalanuvçining tasviridan stil standartidagi har bandni (şrift, rang, har elementning kirişi, velocity, töxtaşi, Hook / Body / CTA) talab qilib oladi. "Yangi stil yasa", "şu videoni stil qil", "stilni analiz qil" deyilganda işlat.
---

# Style Creator

**Vazifasi:** stil yasaş va uni Reels Editor'ga qöşiş. Montaj qilmaydi, montajni Reels Editor qiladi.

Umumiy tuzilma: repo ildizidagi `README.md`.

## Fayllar
- `standart.md`: **stil standarti.** Har stil javob berişi şart bölgan bandlar (A–K), limitlar va har animatsiya uçun 9 parametr (kiriş, masofa, davomiyligi, velocity, qanday töxtaşi, effekt, turğan holat, ketiş, ovoz).
- `shablon_STYLE.md`: stil faylining böş shabloni, standart kodlari bilan.

## Natija (har stil uçun)
```
.claude/skills/reels-editor/styles/<nom>/
  style.json      # aniq qiymatlar (qonun): HEX, px, soniya, cubic-bezier. Format: reels-editor/schema/style.schema.json
  STYLE.md        # shablon_STYLE.md böyiça töldirilgan tuşuntiriş (standart kodlari A–K)
  reference/      # namunadan kadrlar va effekt lentalari (har biri < 1 MB)
  fonts/          # bepul litsenziyali şrift fayllari (bölsa)
```
Keyin `reels-editor/styles/README.md` dagi stillar röyxatiga bir qator qöşiladi.

**style.json va STYLE.md bir xil gapirişi kerak.** STYLE.md dagi har qiymat style.json da bor; zid kelsa style.json yutadi. style.json da har komponentning `standard` maydoni standart kodini (C2, C5, D...) aytadi. Namuna: `reels-editor/styles/mars/style.json`.

---

## Dizayn tamoyillari

1. **Ölçangan qiymat, töqilgan qiymat emas.** Namunadan: rang pipetka bilan, vaqt kadr soni bilan, joy piksel bilan. Aniq bölmasa ⚠ va sababi.
2. **Brendga boğlanmaydi.** Logo, brend nomi, brend rangi stilga kirmaydi. Stil ular uçun slot qoldiradi: ta'kid rangi (B1), şrift (B2), logo (C14).
3. **Qayta işlatiladi.** Stil bitta videoni tasvirlamaydi, istalgan mavzuga qöllanadigan qoidalar beradi. Şuning uçun H-jadval (vaziyat → yeçim) muhim: Reels Editor har vaziyatda nima qiliş kerakligini undan oladi.
4. **Limitlar buzilmaydi** (`standart.md` boşida): ≤2 şrift, ≤3 rang, ≤3 ötiş va hokazo.
5. **3 qatlam:** tokenlar (B) → komponentlar (C) → qismlar (G, H, I). Komponent faqat tokenlardan yiğiladi.
6. **Hamma qiymat 1080×1920 @30 fps da.** Vaqt s va kadrda yoziladi.

Boşlanğiç qiymatlar (namuna bölmasa yoki tekşiriş uçun):
- şrift ölçami: subtitr 56–80 px, Hook va sarlavha 90–140 px, raqam 140–260 px;
- tezlik: tez 0.10–0.20 s, örta 0.20–0.40 s, sekin 0.50–1.20 s;
- kirişda ease-out, ketiş kirişdan tezroq (taxminan yarmi);
- ranglar 60-30-10 (neytral, asosiy, ta'kid).

---

## Ish jarayoni

### 1. Kiriş
Söra (aytilmagan bölsa): stil nomi, manba (namuna video / tasvir), video turi (organik / reklama), footage turi.

### 2. Namunani analiz qil
Asboblar: `ffprobe`, `ffmpeg`, Python (PIL, numpy), Whisper. Faylni alohida papkaga qöy, Python'ni `-I` bilan işlat.
1. Pasport: ölçam, fps, davomiylik, audio.
2. Kesişlar: `ffmpeg -vf "select='gt(scene,0.3)',showinfo"`.
3. Kontakt varaqlar: har 0.5 s da 1 kadr, 6×4 tile.
4. Har harakatlanuvçi element uçun kadrma-kadr lenta. Undan 9 parametrni ol: kiriş boşi va oxiri (kadr), masofa, egri çiziq (kadrlar orasidagi siljiş qanday kamayadi), oxirida oşib ketiş bormi.
5. Ranglar: bir neçta kadrdan örtaça HEX.
6. Şrift: harf şakllari (g, y, a, R, raqamlar), 2–3 muqobil, özbek harflari.
7. Joylaşuv: markaz va kenglik px@1080.
8. Ovoz: SFX va musiqa.
9. Matn: transkripsiya va ekranga çiqqan sözlar bilan taqqoslaş, H-jadval uçun.
10. Hook, Body va CTA çegaralari.

### 3. Standartni töldir
`standart.md` ni band-band yur. Har band uçun javob manbai:
- namunada bor → ölçab yoz;
- namunada yöq, lekin stilga kerak (masalan, namunada raqam yöq, lekin C5 töldiriliş şart) → foydalanuvçidan söra yoki stil ruhida dizayn qilib, "namunada yöq, taklif" deb belgila;
- stilda umuman kerak emas → "işlatilmaydi".

Foydalanuvçidan söraladigan narsalar bir xabarda, qisqa röyxat bilan söraladi (masalan: "Raqam qanday çiqsin: pastdan, tepadan yoki 0 dan counter?").

### 4. Limitlarni tekşir
Namuna limitni buzsa, foydalanuvçiga ayt va tanlatib ol.

### 5. Fayllarni yoz
- `style.json`: `mars/style.json` tuzilmasi böyiça, barça qiymatlar raqam bilan. Sxemadan ötkaz (`stylelib.load_style('<nom>')`).
- `STYLE.md`: `shablon_STYLE.md` böyiça.
- reference kadrlar, şrift fayllari. Styles röyxatini yangila.
- Stilga yangi komponent yoki ötiş turi kerak bölsa (masalan, röyxat, strelka): sxemaga, `python/render.py` ga va `after_effects/build_jsx.py` ga ham qöşiladi, aks holda u montajda işlamaydi.

### 6. Sinov render
Reels Editor bilan stilni boşqa footage'ga qöllab 5–10 s sinov qil. Namuna bilan yonma-yon taqqosla, xavfsiz zona çiziqlari bilan telefon ölçamida kör. Sinovdan ötsa, holatini "sinovdan ötgan" qil.

### 7. Yakunla
MEMORY.md ga bir qator, commit va push. Foydalanuvçiga stilning 3–4 asosiy belgisi va ⚠ bandlarni ayt.

---

## Sifat tekşiruvi
- [ ] Standartning A–K bandlari töliq (böş band yöq).
- [ ] Sinov renderda blur, soya va glow çeti kesilmagan: kiriş va ketiş paytidagi kadrlarni kattalaştirib kör, to'rtburçak çegara körinmasin.
- [ ] Limitlar buzilmagan.
- [ ] Har harakatlanuvçi komponentda 9 parametr bor.
- [ ] H-jadvalning har qatori töldirilgan.
- [ ] Hook'da 2–4 variant, CTA'da organik va reklama.
- [ ] Brend slot'lari belgilangan, logo stilga kirmagan.
- [ ] Taxminiy qiymatlarga ⚠ qöyilgan.
- [ ] `style.json` sxemadan ötadi va STYLE.md bilan mos.
- [ ] `styles/README.md` va MEMORY.md yangilangan.


## Ranglar [foydalanuvçi qarori, 2026-12-04]
Stil faqat 3 ta rangdan iborat: matn, asosiy (ta'kid), fon (`palette`). Boşqa hamma rang `colors` da şulardan hisoblanadi (`palette:<nom>+lighten:k` / `+darken:k` / `+alpha:AA`). Namunada ko'p rang bölsa ham, eng muhim 3 tasini tanla va foydalanuvçiga tasdiqlat.

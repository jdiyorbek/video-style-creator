# video-style-creator

Video montaj tizimi: Reels va reklama videolarini stillar asosida montaj qiliş. Ikki kompyuterdagi Claude uçun umumiy xotira ham şu yerda (`MEMORY.md`).

## Tizim qanday işlaydi

```
 namuna video / tasvir
          │
          ▼
 ┌──────────────────┐   standart.md böyiça      ┌───────────────────────────────┐
 │  STYLE CREATOR   │ ─────────────────────────▶ │  REELS EDITOR                 │
 │  stil yasaydi    │   styles/<nom>/            │  styles/  (10, 20, 100 stil)  │
 └──────────────────┘     style.json + STYLE.md  │  umumiy montaj qoidalari      │
                                                 │  montaj qiladi                │
 xom video + stil nomi ─────────────────────────▶│                               │
                                                 └───────────────┬───────────────┘
                                                                 ▼
                                               sinovlar/<video>/timeline.json  (montaj rejasi)
                                                                 │
                                                                 ▼
                                               after_effects/build_jsx.py → <video>.jsx
                                                                 │
                                                  ┌──────────────┴──────────────┐
                                                  ▼                             ▼
                                         emulate.py (Linux)              After Effects
                                         output/<video>.mp4              (foydalanuvçida)
```

### Yagona tizim: hammasi aniq faylda
| Fayl | Nima | Kim yozadi |
|---|---|---|
| `styles/<nom>/style.json` | stilning **qonuni**: HEX ranglar, px ölçamlar, soniyalar, cubic-bezier easing | Style Creator |
| `styles/<nom>/STYLE.md` | odam uçun tuşuntiriş (standart kodlari). Zid kelsa `style.json` yutadi | Style Creator |
| `sinovlar/<video>/timeline.json` | bitta videoning montaj rejasi: bölaklar, kadrlar, matn, raqam, beyj, ötişlar | Reels Editor |
| `exporters/*` | timeline + stil → After Effects `.jsx`; mp4 va kadrlar şu `.jsx` dan (`emulate.py`). Körsatilgan narsa = AE'dagi narsa | kod |

Formatlar `reels-editor/schema/` da (JSON Schema). Dastur stil qiymatini heç qaçon özi "taxmin qilmaydi": hammasi `style.json` dan.

- **Style Creator** stil yasaydi. Har stil bir xil **standart** böyiça yoziladi: 2 tagaça şrift, 3 tagaça rang, har element qanday kiradi, velocity, qanday töxtaydi, raqam qanday çiqadi, Hook / Body / CTA da nima böladi. Yasalgan stilni Reels Editor içidagi `styles/` papkasiga soladi.
- **Reels Editor** montaj qiladi. Umumiy Reels qoidalari (xavfsiz zonalar, kesiş, ritm, öqiş tezligi) va tanlangan stil böyiça xom videoni tayyor videoga aylantiradi.

Stil "video qanday körinadi", Reels Editor "Reels qanday montaj qilinadi" degan savolga javob beradi.

## Papkalar

```
CLAUDE.md                          # Claude uçun qoidalar
MEMORY.md                          # umumiy xotira (har sessiya boşida öqiladi)
README.md                          # şu fayl: tizim tuzilmasi
.claude/skills/
  style-creator/
    SKILL.md                       # stil yasaş jarayoni
    standart.md                    # STIL STANDARTI: har stil javob beradigan bandlar (A–K) va limitlar
    shablon_STYLE.md               # stil faylining böş shabloni
  reels-editor/
    SKILL.md                       # umumiy montaj qoidalari va ish jarayoni
    styles/
      README.md                    # stillar röyxati
      <nom>/style.json             # stil qiymatlari (qonun)
      <nom>/STYLE.md               # stil tuşuntirişi + reference/ + fonts/
    schema/                        # style.json va timeline.json formatlari
    exporters/
      stylelib.py                  # umumiy: yuklaş, tekşiriş, brend, easing
      python/                      # render.py (mp4), preview.py (kontakt varaq)
      after_effects/               # build_jsx.py → .jsx skript (README.md içida)
sinovlar/                          # sinov videolarining montaj rejalari
  <video>/timeline.json            # har video montaj rejasi (+ transcript.json, ae/)
arxiv/                             # işlatilmaydigan eski narsalar (skill sifatida yuklanmaydi)
  mars/                            # birinçi stil, eski formatda
output/                            # tayyor videolar (git'ga kirmaydi)
```

## Standart (qisqaça)

| Kod | Nima |
|---|---|
| A | Umumiy: nom, kayfiyat, video turi, footage |
| B | Tokenlar: ranglar, şriftlar, ölçamlar, tezlik, easing |
| C | Komponentlar: Hook matni, subtitr, raqam, beyj, plaşka, röyxat, strelka, logo slot... Har biri 9 animatsiya parametri bilan |
| D | Ötişlar (≤ 3) |
| E | Footage: crop, zoom, rang, kesiş ritmi |
| F | Ovoz: musiqa, SFX |
| G | Hook: birinçi kadr, 2–4 variant, Hook → Body ötişi |
| H | Body: vaziyat → yeçim jadvali (raqam aytilsa, röyxat bölsa, savol bölsa...) |
| I | CTA: organik, reklama, oxirgi kadr |
| J | Qilma |
| K | Aniq bölmaganlar |

Töliq: `.claude/skills/style-creator/standart.md`.

## Qanday işlatiladi
- Yangi stil: "Şu videodan yangi stil yasa" (namuna video bilan) yoki stilni sözda tuşuntir.
- Montaj: "Şu videoni <stil> stilida Reels qilib ber" (xom video bilan).
- After Effects: "Şuni After Effects uçun qil": `.jsx` beriladi, AE'da File → Scripts → Run Script File.
- Yangi qoida: "Mana bu qoida bölsin". Umumiy montaj qoidasi bölsa Reels Editor'ga, stil talabi bölsa standartga qöşiladi.

# Xotira (MEMORY)

Bu fayl ikki kompyuter orasidagi umumiy xotira. Claude har sessiya boşida uni öqiydi va oxirida yangilaydi.

Oxirgi yangilaniş: 2026-12-03

## Men haqimda
- Video montajçiman: informatsion Reels va reklama videolari bilan işlayman.
- Ikki xil kompyuterda Claude Code işlataman, şuning uçun xotira şu yerda turadi.

## Loyihalar
- video-style-creator: video uslub skill'larini yasaş uçun repo. Skill'lar .claude/skills/ da.

## Qiliş kerak
- [ ] Mars stilini quloq bilan tekşiriş: SFX bor-yöqligi va şrift nomi (Gilroy deb taxmin qilingan)
- [ ] Vektor AI videosidagi matnlarni tekşiriş: ismlar, "Vektor AI" yozilişi, ba'zi iboralar ASR'dan taxminiy
- [ ] Informatsion Reels va reklama bitta stilning 2 varianti bölsinmi yoki alohida stil: qaror qiliş

## Stillar
- **Style Creator** (.claude/skills/style-creator/): stil yasaydigan skill. Har stil Hook → Body → CTA ga bölinadi, `shablon.md` bölimlari bilan yoziladi. Qoidalar: ≤2 şrift oilasi, ≤3 rang (60-30-10), brendga boğlanmaydi (logo faqat slot).
- **Reels Editor** (.claude/skills/reels-editor/): stilni xom videoga qöllab tayyor Reels qiladi (ASR → Hook/Body/CTA → config → render → tekşiruv).
- **Mars** (arxivda: arxiv/mars/, skill sifatida yuklanmaydi): gapiruvçi Reels. Oq matn kökrakda, töq sariq-qizil ta'kid (#F04014), typewriter va söz-söz blur, 0 dan counter, uçib keladigan beyjlar, oq va piksel çaqnaş ötişlari.
  - Render dvigateli: arxiv/mars/engine/mars_render.py (Python+PIL+ffmpeg, config JSON bilan). Namuna config: vektor_cfg.py. Şrift: Manrope (Gilroy örniga).

## Muhim qarorlar
- 2026-12-03: Qoida: öngdan qança böş joy (margin/padding) qolsa, çapdan ham şunça qoladi. Style Creator'ga 2.9-bölim qilib yozildi. Yangi qoidalar aytilsa, skill'ga qöşib boriladi.
- 2026-12-03: Mars arxivga (arxiv/) olindi. Stil yasaydigan skill nomi: Style Creator.
- 2026-12-03: Video 3 qismga bölinadi: Hook (boşida yozuv yoki tablo), Body (gap, raqam, motion), CTA (organik: obuna/komment; reklama: pastdagi tugmani bosing). Avval stil yasaydigan skill, keyin stillar.
- 2026-12-02: GitHub'dagi eski 45 ta repo arxivlandi va private qilindi. Ulangan ilovalar (Vercel, Render, Netlify, Cloudflare, DigitalOcean, Northflank) uzildi.

## Bajarilgan
- [x] 2026-12-02: Repo oçildi, xotira tizimi (CLAUDE.md + MEMORY.md) qöyildi.
- [x] 2026-12-02: Birinçi stil, "Mars", namuna videodan kadrma-kadr tahlil qilinib skill qilib yozildi.
- [x] 2026-12-03: Mars stilida birinçi video: "Vektor AI" (Kesilmagan.mp4 dan, 9:16, 57 s). Oq futbolkali kadrlarda matn tagiga yengil soya qöşildi (Mars qoidasidan çetlaniş).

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
- **Mars** (.claude/skills/mars/): gapiruvçi Reels. Oq matn kökrakda, töq sariq-qizil ta'kid (#F04014), typewriter va söz-söz blur, 0 dan counter, uçib keladigan beyjlar, oq va piksel çaqnaş ötişlari.
  - Render dvigateli: .claude/skills/mars/engine/mars_render.py (Python+PIL+ffmpeg, config JSON bilan). Namuna config: vektor_cfg.py. Şrift: Manrope (Gilroy örniga).
- Stil karkasi (har stilda bölişi kerak bölimlar): ranglar, şriftlar, matn turlari, animatsiya, footage, full screen va fon, ötişlar, grafik elementlar, joylaşuv, ovoz, ritm, "qilma" röyxati.

## Muhim qarorlar
- 2026-12-02: GitHub'dagi eski 45 ta repo arxivlandi va private qilindi. Ulangan ilovalar (Vercel, Render, Netlify, Cloudflare, DigitalOcean, Northflank) uzildi.

## Bajarilgan
- [x] 2026-12-02: Repo oçildi, xotira tizimi (CLAUDE.md + MEMORY.md) qöyildi.
- [x] 2026-12-02: Birinçi stil, "Mars", namuna videodan kadrma-kadr tahlil qilinib skill qilib yozildi.
- [x] 2026-12-03: Mars stilida birinçi video: "Vektor AI" (Kesilmagan.mp4 dan, 9:16, 57 s). Oq futbolkali kadrlarda matn tagiga yengil soya qöşildi (Mars qoidasidan çetlaniş).

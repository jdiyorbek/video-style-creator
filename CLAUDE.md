# Claude uçun qoidalar

Bu repo foydalanuvçining umumiy xotirasi. U ikki xil kompyuterda Claude Code bilan işlaydi, çatlar esa kompyuterlar orasida köçmaydi. Şuning uçun xotira MEMORY.md faylida saqlanadi.

## Har bir sessiya boşida
- MEMORY.md ni to'liq öqi va undagi ma'lumotlarni hisobga ol.
- README.md ni öqi: unda tizim tuzilmasi bor (Style Creator → Reels Editor → styles/).

## Sessiya davomida va oxirida
- Muhim qaror, yangi ma'lumot yoki qiliş kerak bölgan iş çiqsa, MEMORY.md ga qöş.
- Bajarilgan işni "Qiliş kerak" bölimidan "Bajarilgan" bölimiga köçir.
- Özgarişni commit qilib, GitHub'ga push qil, şunda ikkinçi kompyuterda ham körinadi.
- MEMORY.md ni qisqa va tartibli saqla, eskirgan narsalarni öçir.

## Skill'lar
- Skill'lar .claude/skills/ papkasida turadi, har biri alohida papkada, içida SKILL.md.
- Ikki skill bor: style-creator (stil yasaydi) va reels-editor (montaj qiladi). Stillar skill emas, ular reels-editor/styles/<nom>/ da turadi: style.json (aniq qiymatlar, qonun) + STYLE.md (tuşuntiriş).
- Har video montaj rejasi sinovlar/<video>/timeline.json da. Render va After Effects skripti reels-editor/exporters/ dagi kod bilan şu fayllardan yasaladi.
- graphify skill'i örnatilgan (/graphify). Uni işlatişdan oldin `graphify` buyrug'i bormi tekşir, yöq bölsa `pip install graphifyy` bilan örnat (paket nomida ikkita y).
- Graf natijalari graphify-out/ papkasida saqlanadi va repo'ga commit qilinadi, şunda keyingi sessiyalarda qayta qurilmaydi.

## Til
- Foydalanuvçi bilan özbekça, yangi lotin alifbosida (ö, ğ, ş, ç) gaplaş.

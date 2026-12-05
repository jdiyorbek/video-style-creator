# Xotira (MEMORY)

Bu fayl ikki kompyuter orasidagi umumiy xotira. Claude har sessiya boşida uni öqiydi va oxirida yangilaydi.

Oxirgi yangilaniş: 2026-12-03

## Men haqimda
- Video montajçiman: informatsion Reels va reklama videolari bilan işlayman.
- Ikki xil kompyuterda Claude Code işlataman, şuning uçun xotira şu yerda turadi.

## Loyihalar
- video-style-creator: video uslub skill'larini yasaş uçun repo. Skill'lar .claude/skills/ da.

## Qiliş kerak
- [ ] Mars stilini foydalanuvçi yuboradigan video bilan sinab, xatolardan stil va qoidalarni tuzatiş
- [ ] Mars stilini quloq bilan tekşiriş: SFX bor-yöqligi va şrift nomi (Gilroy deb taxmin qilingan)
- [ ] Vektor AI videosidagi matnlarni tekşiriş: ismlar, "Vektor AI" yozilişi, ba'zi iboralar ASR'dan taxminiy
- [ ] xom1 (Kapitalbank hamkorligi) sinovi: foydalanuvçi javob bermagan savollar: alifbo (hozir eski), kompaniya nomi ("Vincir Consult Group"?), noaniq gaplar (10.9 s, 41.7 s), full screen motion (3 ta taklif: 18.4, 27.2, 36.1 s), qora oxir. Qoldiq XATO: 39.0 s matn qöl ustida.
- [ ] After Effects skriptini (sinovlar/reels5/ae/reels5.jsx) foydalanuvçi AE'sida sinaş. AE versiyasi va OS (Windows/Mac) hali aytilmagan
- [ ] Skill'ga yozilmagan (foydalanuvçi "yozaymi?" ga javob bermagan, hozir faqat sinovlar/xom1 da): subtitr oxirida nuqta/vergul/ikki nuqta yöq; yozuv gapiriş tezligiga boğliq emas, 0.5 s da çiqadi (enter_total, 1 s / 2 s ham mumkin); kalit söz gap tartibini buzmaydi (KAPITALBANK / bilan hamkorlik); motion içida ham xavfsiz zona (reklamada qayta hisoblanadi)
- [ ] B-roll avtomatik aniqlaş: prototip xom1 da töğri ajratdi (9.6–11, 27.6–29.6, 31.3–36.2 s), skill'ga qöşiş va B-roll'da yozuv qoidalari kelişilmagan
- [ ] Full screen motion: ref01 (motion/fullscreen/reference/ref01) örganildi; xom1 18.4–23.1 s da "obyekt-markazda" sinovi (sinovlar/xom1/motion_test.py -> output/xom1_motion.jsx). Foydalanuvçi fikri va eksportçiga qöşiş kutilmoqda; yana reference'lar keladi (röyxat 3 xil, diagramma)
- [ ] Informatsion Reels va reklama bitta stilning 2 varianti bölsinmi yoki alohida stil: qaror qiliş

## Tizim
- Tuzilma README.md da. Style Creator standart.md böyiça stil yasab, reels-editor/styles/<nom>/ ga soladi (style.json + STYLE.md). Reels Editor umumiy montaj qoidalari + stil böyiça montaj qiladi.
- Yagona tizim: style.json (qonun) + sinovlar/<video>/timeline.json (montaj rejasi) → exporters/: python/render.py (mp4), after_effects/build_jsx.py (.jsx). Hamma qiymat fayldan, kodda qattiq yozilgan stil yöq.
- Montaj rejalari: sinovlar/reels5, sinovlar/vektor, sinovlar/xom1. Manba video yöllari bu kompyuterniki, boşqa joyda `--source` bilan almaştiriladi.
- Stillar: **mars** (qoralama, standart böyiça qayta yozildi, sinov kutilmoqda). Eski tahlil: arxiv/mars/SKILL.md.

## Muhim qarorlar
- 2026-12-05: Oddiy subtitr kirişlari: typewriter (özgarmaydi) + yangi `gather` (siljib to'planiş: söz öngdan 120 px blur bilan suzib keladi, qator markazda qoladi; foydalanuvçining Mars reference videosidagi "o'z filialingiz administratsiyasiga kelib" joyidan). Eski blur_words işlatilmaydi.
- 2026-12-04: Nutq: faster-whisper (huggingface) muhitda yöpiq; openai-whisper large-v3 (openaipublic.azureedge.net ruxsatli) işlaydi, torch PyPI dan. MediaPipe modellari scratchpad/models/mp da (detect.py --models).
- 2026-12-03: Hamma subtitr gap (chunk) böyiça çiqadi: typewriter gap boşidan bir tekis yozadi, blur sözlar gap boşidan ketma-ket (0.09 s) oqib keladi; sözlar nutqni kutmaydi. Ikki yozuv ustma-ust tuşmaydi. Reels Editor montajdan oldin foydalanuvçidan rang, söz çiqişi, joy va video turini söraydi (0-bölim, 6-qadam).
- 2026-12-04: Subtitr söz-söz emas: aralaş. 4–5 eng muhim joy KATTA (C4, `"key": true`): asosiy ranglarda (#FF4F21 → #F04014, oqqa yaqin rang yöq), eni 2-qator bilan teng; hamma subtitrda qatorlar orasi 14 px (bitta blokdek); Hook savol bölmasa oddiy söz (xom1: "YANGILIK!"); qolgani töliq gap yoki ma'nosi. Pastdagi 12-03 qoidasi faqat foydalanuvçi "töliq yoz" desa. xom1 şu bilan qayta qilindi.
- 2026-12-03: Subtitr qisqartirilmaydi: 5–6 sözlik bitta kontekstli gap töliq çiqadi; faqat uzun gap qisqaradi yoki chunkka bölinadi. Montajdan oldin "qisqartiraymi?" deb söraladi. Reels 5 subtitrlari töliq gapga özgartirildi; ASR noaniq joylar (5.5–7.6, 17.5–19.9, 48.4–49.7 s) foydalanuvçi tasdiqlaşini kutadi.
- 2026-12-03: Töliq gap ekranda kamida 1.0 s turishi şart (oxirgi söz yozilib, darrov yöqolmasin). Kod tezlaştiradi, sığmasa XATO: gapni qisqartir yoki chunk'larni birlaştir. Reels 5 da 16–26 s va 44–48 s chunk'lari şunga birlaştirildi.
- 2026-12-03: AE'da badge tekis rang, raqam esa faqat oç pastki rangda çiqardi. Sabab: text va shape qatlamlarida effekt nuqtalari (Ramp) comp ölçamidagi yuzada, qatlam boşi (0,0) = (W/2, H/2). build_jsx va emulate.py tuzatildi; badge/pill'ga gradient qatlami qöşildi (tepasi oçroq, pasti töqroq, 0.22).
- 2026-12-03: Hook → Body va Body → CTA ötişi: piksel çaqnaş (xira, swipe'ga öxşagan) rad etildi. Örniga `diag`: `#F04014` polosa öng-pastdan 45° bilan kirib ekranni yopadi, kesiş, çap-yuqoriga çiqib ketadi; keskin çet, blur yöq.
- 2026-12-03: `diag` (bir xil rang polosa) ham yoqmadi. Endi `mosaic_cut`: videoning öz mozaika polosasi öng-pastdan 45°, çetida mayda va yarim şaffof kvadratlar, örtasida katta; polosa örtasi kesiş çizigi. Manba allaqaçon kesilgan bitta video bölgani uçun AE'da qöşni kadrning vaqti surilgan qisqa nusxasi + Linear Wipe işlatiladi.
- 2026-12-03: mosaic_cut yangilandi: kesişda butun ekran mozaika, kvadratlar 24–60 px (farq kiçikroq), içida asosiy rangli kubikçalar.
- 2026-12-03 (namuna kadri): mosaic_cut kesişda oqarib deyarli oppoq böladi (92%), keyin teskari; kvadratlar deyarli bir xil 40–54 px; kubikçalar faqat butun ekran payti, butun katak va qisqa qatorlar.
- 2026-12-03: YAKUNIY: ötişlar umuman işlatilmaydi (pixel, diag, mosaic_cut hammasi yoqmadi). Hook → Body, Body → CTA va boşqa joylarda oddiy kesiş. Keyingi qadam: Hook, foydalanuvçi reference yuboradi.
- 2026-12-03: Hook = `hook_card` tablosi (reference "BOYIB KETISH FORMULASI"): subtitr yöq, savolning qisqa varianti katta harfda, töq jigarrang tablo + to'q sariq ramka/gradient matn; 0 dan oçilib ko'tariladi, suzib turadi, kesişda birdan yöqoladi. Reels 5: "BANK NIMAGA / QARAYDI?".
- 2026-12-03: Full screen motion qoidasi (SKILL 1.9): montajdan oldin söraladi: bölsinmi, nečta, qanday (reference), qaysi gaplarga; foydalanuvçi aytgan gaplarga aynan qöyiladi. 0-bölim 6-qadamga Hook va ötiş savollari ham qöşildi. Reels 5 uçun full screen motion: javob va reference kutilmoqda.
- 2026-12-03: Montajdan oldin ekrandagi yozuvlar alifbosini söra (yangi: ö ğ ş ç yoki eski: o‘ g‘ sh ch), foydalanuvçi juda muhim dedi. Reels 5 yozuvlari hozir eski alifboda, javob kutilmoqda. Full screen motion'ni foydalanuvçi bilan birga kelişib qilamiz ("Har yili o‘sish" ustunli grafik maketi körsatildi).
- 2026-12-03: Mars typewriter'ga piksel/mosaic/glitch variantlari sinaldi, foydalanuvçiga yoqmadi: asl holatiga (coral → oq, per-harf) qaytarildi. Remote Control (foydalanuvçi kompyuterida AE) işlatilmaydi: hammasi şu yerda .jsx + emulate.py orqali.
- 2026-12-03: Qoida (buzilmaydi): foydalanuvçiga körsatiladigan har kadr va video .jsx dan (build_jsx.py → emulate.py) çiqadi. Python render.py faqat ölçov va qoidalar uçun.
- 2026-12-03: AE skripti Linux'da after_effects/emulate.py bilan .jsx ma'lumotining özidan render qilinib tekşiriladi (expression'lar node'da). Foydalanuvçiga .jsx faqat şundan keyin beriladi. Sabab: Python toza, AE xato bölib çiqqan edi.
- 2026-12-03: Yangi qoida (buzilmaydi): blur, soya, glow çeti heç qaçon to'rtburçak bölib kesilmaydi (söz qutiga solingandek körinmaydi). Style Creator standartida va Reels Editor 1.4 da, kodda check_edges tekşiradi. Sabab: Reels 5 da "Bank" sözining blur'i qutidek kesilgan edi.
- 2026-12-03: Yangi qoida (buzilmaydi): har videoda montajdan oldin tekşiruv qilinadi: qoidalarni qayta öqiş, xavfsiz zona, asosiy obyekt, yozuv joyi, öqiş vaqti. Reels Editor SKILL.md, 0-bölim.
- 2026-12-03: Reels Editor qoidalari (xavfsiz zona, simmetriya, öqiş vaqti, yuz/qölni yopmaslik) endi kodda majburiy, faqat matnda emas. Yuz va qöllarni detect.py (MediaPipe) topadi. Sabab: Reels 5 da 20 yozuvdan 11 tasi xavfsiz zonani buzgan edi.
- 2026-12-03: Hammasi yagona tizimga birlaşdi: stil ham, montaj ham aniq JSON faylda, har dastur (Python, After Effects, keyin Premiere) uçun eksportçi şu fayldan bir xil natija yasaydi. AE skripti haqiqiy AE'da hali sinalmagan.
- 2026-12-03: Sinov videolari 1080p, 5 Mbps qilib yuboriladi (katta fayl yuklab oliş qiyin).
- 2026-12-03: Yangi umumiy montaj qoidalari (buzilmaydi): subtitr öqib ulgurişga yetarli turadi (öqiş vaqti, gap tugagaç yana 1–2 s); asosiy obyekt (yuz, mahsulot) heç qaçon yopilmaydi, yozuv uning tepasi, pasti yoki yonida.
- 2026-12-03: Tuzilma: Style Creator stil yasaydi va Reels Editor içiga soladi (10–100 stil böliş mumkin). Har stil bir xil standartga javob beradi (A–K, har element uçun 9 animatsiya parametri). Umumiy montaj qoidalari (xavfsiz zona, kesiş) Reels Editor'da.
- 2026-12-03: Qoida: öngdan qança böş joy (margin/padding) qolsa, çapdan ham şunça qoladi. Reels Editor'ning 1.3-bölimida (buzilmaydi). Yangi qoidalar aytilsa, skill'ga qöşib boriladi.
- 2026-12-03: Mars arxivga (arxiv/) olindi. Stil yasaydigan skill nomi: Style Creator.
- 2026-12-03: Video 3 qismga bölinadi: Hook (boşida yozuv yoki tablo), Body (gap, raqam, motion), CTA (organik: obuna/komment; reklama: pastdagi tugmani bosing). Avval stil yasaydigan skill, keyin stillar.
- 2026-12-02: GitHub'dagi eski 45 ta repo arxivlandi va private qilindi. Ulangan ilovalar (Vercel, Render, Netlify, Cloudflare, DigitalOcean, Northflank) uzildi.

## Bajarilgan
- [x] 2026-12-05: Skill içida motion/fullscreen bölimi oçildi (stildan alohida, qoidalari MOTION.md da); beyj pastdan elastik, raqam 0 dan elastik
- [x] 2026-12-03: Mars stilining birinçi sinovi: "Reels 5" (bank va hisobot haqida intervyu, 54 s). Foydalanuvçi fikrini kutyapmiz.
- [x] 2026-12-03: graphify skill'i örnatildi va birinçi graf quruldi (graphify-out/).
- [x] 2026-12-02: Repo oçildi, xotira tizimi (CLAUDE.md + MEMORY.md) qöyildi.
- [x] 2026-12-02: Birinçi stil, "Mars", namuna videodan kadrma-kadr tahlil qilinib skill qilib yozildi.
- [x] 2026-12-03: Mars stilida birinçi video: "Vektor AI" (Kesilmagan.mp4 dan, 9:16, 57 s). Oq futbolkali kadrlarda matn tagiga yengil soya qöşildi (Mars qoidasidan çetlaniş).

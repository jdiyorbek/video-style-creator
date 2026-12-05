# Full screen motion

Kadrni butunlay yopadigan qisqa motion grafika. Umumiy qoidalari: `SKILL.md` 1.9. Bu fayl esa motion'lar qanday körinişi va qaçon işlatilişi haqida.

## Qoidalar [foydalanuvçi qarori, 2026-12-05]
1. **Faqat tasvirlaş uçun.** Full screen motion har doim işlatilmaydi. U gapdagi biror narsani körsatib beriş kerak bölganda qöyiladi.
   Masalan: "bankdan pul olsangiz, uni şunça foiz bilan qaytarasiz". Ekranda bank ikonkasi, odam va ular orasida yuradigan pul çiqadi.
2. **B-roll yöq joyga.** Tasvirlanadigan gapga B-roll bölmasa, şu yerga motion qöyiladi. B-roll bor joyga motion qöyilmaydi.
3. **Turlari reference'dan örganiladi.** Har tur uçun foydalanuvçi bir neçta reference beradi. Ulardan şu narsalar yozib olinadi:
   - tuzilma: elementlar qanday joylaşadi;
   - harakat: kiriş, ketma-ketlik, tezlik, easing, töxtaş;
   - qaysi gapga mos keladi.
   Turlar (röyxat davom etadi):
   - `royxat/`: "birinçidan… ikkinçidan…", afzalliklar röyxati;
   - `diagramma/`: ösiş, foiz, solişiriş;
   - `vaziyat/`: biror holatni ikonka va harakat bilan körsatiş.
4. **Stilga moslanadi.** Motion faqat tuzilma va harakatni beradi. Ranglar, şrift va easing videoning tanlangan stilidan (`styles/<nom>/style.json`) olinadi. Reference'dagi ranglar va şrift köçirilmaydi.
5. **Taqiqlar va özgartirişlar.** Foydalanuvçi biror motion haqida "bunday qilma" yoki "buni özgartir" desa, öşa motion faylining "Taqiqlar" qismiga yoziladi.
6. **Sinovdan keyin işlatiladi.** Yangi motion avval namuna sifatida yasaladi (`.jsx` + video) va foydalanuvçiga körsatiladi. U "tayyor" demaguniça montajda işlatilmaydi.
7. **Tanlaş.** Montajda gap öqiladi va unga mos motion turi taklif qilinadi (SKILL.md 0-bölim, 6-qadam, 9-savol). Qaysi gapga qöyişni foydalanuvçi tasdiqlaydi.

## Papka tuzilmasi
```
fullscreen/
  MOTION.md                  # şu fayl
  reference/<ref>/           # foydalanuvçi bergan reference: ANALIZ.md + kadrlar
  <tur>/<nom>/
    motion.json              # aniq qiymatlar: elementlar, vaqtlar, harakat (rang va şrift stildan)
    MOTION.md                # qaçon işlatiladi, qanday körinadi, taqiqlar
    reference/               # foydalanuvçi bergan namuna kadrlar
```

## Motion'lar röyxati
| Tur | Nom | Qaçon işlatiladi | Holat | Qöşilgan |
|---|---|---|---|---|
| vaziyat | obyekt-markazda | biror narsa haqida gap: markazda ikonka/obyekt, atrofida matn (ref01) | örganildi, namuna yasalmagan | 2026-12-05 |
| royxat | kartoçka | 2–4 punktli röyxat, har punktga rasm yoki kadr (ref01) | örganildi, namuna yasalmagan | 2026-12-05 |
| (umumiy) | matn ierarxiyasi, ta'kid doirasi, fon, ötişlar | har motion içida işlatiladigan qismlar (ref01) | örganildi | 2026-12-05 |

Reference tahlillari: `reference/<ref>/ANALIZ.md`.

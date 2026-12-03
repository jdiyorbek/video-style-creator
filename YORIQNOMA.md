# Yo'riqnoma: skill'larni boşqa çat yoki kompyuterda işlatiş

## 1. Eng muhimi: branch
Hamma iş hozir `claude/upbeat-rubin-3rp8g0` branch'ida turibdi. `main` da faqat README bor.
Yangi Claude sessiyasi odatda `main` dan boşlanadi, şunda skill'lar, stil va MEMORY.md körinmaydi.

Ikki yöl bor:
- **Yaxşisi:** branch'ni `main` ga birlaştiriş (Pull Request oçib, merge qiliş). Keyin har qanday yangi sessiya hammasini köradi. Buni Claude'dan "PR oçib main'ga birlaştir" deb söraş mumkin.
- **Vaqtinça:** yangi sessiya oçganda branch sifatida `claude/upbeat-rubin-3rp8g0` ni tanlaş.

## 2. Claude Code (web yoki ilova) da yangi çat
1. claude.ai/code ni oç va yangi sessiya boşla.
2. Repo: `jdiyorbek/video-style-creator`; branch: `main` (birlaştirilgandan keyin) yoki `claude/upbeat-rubin-3rp8g0`.
3. Claude repo'dagi `CLAUDE.md` ni özi öqiydi: u MEMORY.md, README.md ni öqiydi, özbekça (yangi alifboda) gapiradi.
4. Videoni yukla va yoz, masalan: "Şu videoni Reels qilib ber, mars stilida".
5. Claude montajdan oldin söraydi:
   - yozuvlar alifbosi;
   - ranglar;
   - sözlar qanday çiqişi, joyi va ölçami;
   - qisqartiriş;
   - Hook;
   - ötiş;
   - full screen motion.

   Javob ber yoki "özing hal qil" de.
6. Natija: `sinovlar/<video>/timeline.json` (reja) va After Effects uçun `.jsx` skript. Claude uni çatga yuboradi.

## 3. After Effects'da oçiş
1. Gilroy yoki Manrope şrifti kompyuterda örnatilgan bölsin (`.claude/skills/reels-editor/styles/mars/fonts/Manrope.ttf`).
2. After Effects: File → Scripts → Run Script File → `.jsx` ni tanla.
3. Video fayl topilmasa, AE söraydi: original videoni körsat.
4. Hamma narsa boşqariladigan qatlam bölib çiqadi: subtitr, Hook tablosi, badge, raqam.

## 4. Öz kompyuteringizda Claude Code (terminal yoki desktop) bilan
```bash
git clone https://github.com/jdiyorbek/video-style-creator.git
```
```bash
cd video-style-creator
```
```bash
git checkout claude/upbeat-rubin-3rp8g0
```
Kerakli dasturlar (Linux'da tekşiruv render uçun):
- Python 3;
- `pip install numpy pillow opencv-python jsonschema mediapipe`;
- ffmpeg.

Keyin şu papkada `claude` ni işga tuşir va 2-bölimdagidek işla.

## 5. Ikki kompyuter orasida
- Claude har sessiya oxirida özgarişlarni commit va push qiladi (CLAUDE.md da yozilgan).
- Ikkinçi kompyuterda işni boşlaşdan oldin `git pull`.
- Yangi qaror yoki qoidalar MEMORY.md va skill fayllariga yoziladi, çat köçmasa ham saqlanadi.

## 6. Qaysi skill nima qiladi
- **reels-editor:** "Reels qilib ber", "montaj qil", "<stil> stilida qil". Montaj qoidalari `.claude/skills/reels-editor/SKILL.md` da.
- **style-creator:** "Yangi stil yasa", "şu videoni stil qil". Namuna video yoki tasvirdan yangi stil yasab, `reels-editor/styles/<nom>/` ga soladi.
- **Stillar:** hozir bitta, `mars`.

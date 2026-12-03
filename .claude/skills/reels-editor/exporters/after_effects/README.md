# After Effects eksportçisi

`timeline.json` + `style.json` → After Effects'da oçiladigan `.jsx` skript. Skript AE'ning özida töliq kompozitsiya yasaydi: footage, crop, matn, raqam, beyj, ötişlar. Hamma qatlam keyin qölda tahrirlanadi.

## Yasaş (Claude yoki terminal)
```bash
python3 build_jsx.py ../../../../../sinovlar/<nom>/timeline.json ../../../../../sinovlar/<nom>/ae/<nom>.jsx \
    --source main="D:/Video/Reels 5.mp4"
```
- `--source <nom>=<yöl>`: manba videoning **foydalanuvçi kompyuteridagi** yöli (ixtiyoriy). Yöl topilmasa, skript AE'da videoni tanlaş oynasini oçadi.
- Windows yöllarida `/` işlatiladi (`D:/Video/x.mp4`).
- Skript yolğiz fayl: içida ma'lumot (`var D = {...}`) va `runtime.jsx` bor.

## AE'da işlatiş
1. Stil şriftlarini örnat (Mars uçun: `styles/mars/fonts/Manrope.ttf`, Manrope-Bold/ExtraBold/SemiBold/Medium).
2. AE: **File → Scripts → Run Script File…** → `.jsx` ni tanla.
3. Loyiha paneli: `<title>` papkasi, içida asosiy kompozitsiya va beyj prekomplari.
4. Oxirida "Eslatma" oynasi taxminiy joylarni aytadi.

## Linux'da tekşiriş: emulate.py
AE skripti foydalanuvçiga berilişidan oldin şu yerda, AE'siz render qilinadi:
```bash
python3 emulate.py <file.jsx> <sheet.jpg> 2.5 14.6 33.5 36.8     # kontakt varaq
python3 emulate.py <file.jsx> <out.mp4>                          # töliq video
```
- `.jsx` içidagi `var D = {...}` ni (AE oladigan ma'lumotning özini) AE qoidalari böyiça çizadi: qatlam tartibi, anchor/position/scale/rotation, in/out, keyframe va easing, matn tayanç çizigi, matn animatorlari, effektlar (match name + indeks), maskalar, prekomplar, adjustment layer, motion blur.
- Expression'lar haqiqiy JavaScript bilan (node) hisoblanadi. Faqat bir AE dvigatelida tasodifan işlaydigan expression bu yerda xato beradi.
- Emulyatsiya qilinmaydigan narsa (yangi effekt, `sourceRectAtTime`, boşqa qatlamdan matte) `XATO` deb çiqadi: uni işlatma yoki avval emulyatorga qöş.
- Bu AE'ning özi emas. Aniq tekşiriladi: nima, qayerda, qaçon, qaysi tartibda, qaysi matn va easing bilan. Taxminiy: AE'ning şrift çizişi va effektlar körinişi (blur kuçi, rang effektlari, Faux Italic burçagi).

## Qanday işlaydi
- Joylaşuv (matn ölçami, qator kengligi, söz joylari) Python render bilan **bir xil kod** bilan hisoblanadi (`python/render.py`), şuning uçun joylar piksel aniqligida bir xil.
- Easing: stildagi cubic-bezier AE keyframe ease'ga (speed + influence) ötkaziladi.
- Effektlar match name bilan, parametrlar indeks bilan qöşiladi: AE tili (ruscha, inglizça) farq qilmaydi.
- Typewriter: matn animatori + Expression Selector: har harf Python'dagi formula bilan çiqadi va rangi stilning bezier easing'i bilan almaşadi.
- Counter: Slider Control + Source Text expression.
- Raqam gradienti: Ramp + Set Matte. Ramp nuqtalari qatlam koordinatasida (matn tayanç çizigi = 0), raqam siyohining tepasidan pastigaça.
- Beyj va plaşka: prekomp + AE motion blur. Matn anchor'i harf siyohining markazida (PIL bilan ölçanadi), Python'dagidek.
- Ötişlar: oq solid / adjustment layer, HOLD keyframe'lar, Mosaic, Linear Wipe.

## Taxminiy joylar (Python render'dan farqi)
- Beyj yozuvining qiyaligi AE'ning Faux Italic'i bilan (Python'da 0.2 shear, ≈11°): burçagi sal farq qilişi mumkin.
- Rang korreksiyasi: Brightness & Contrast + Vibrance + Sharpen (aynan emas).
- Raqamning oç qirrasi (rim) yöq.
- Blur kuçi ≈ ×2 koeffitsiyent bilan ötkazilgan.

## Tekşirilgan
- Sintaksis (`node --check`) va AE obyekt modelining soxta nusxasi (mock) bilan quruq yurgiziş: xatosiz.
- Haqiqiy AE'da hali sinalmagan.

- Gaussian Blur'da Repeat Edge Pixels doim aniq beriladi (matnda öçiq): yoqilsa AE blur'ni qatlam çegarasida kesadi.

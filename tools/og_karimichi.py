"""かりみちの紹介ページの共有画像（1200x630）と、note の見出し画像（1280x670）。
使い方: python3 tools/og_karimichi.py → assets/img/og-karimichi.png と content/note/images/karimichi_header.png"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from og_top import BOLD, INK, MID, SUB, W, H, WHITE, YELLOW, icon, rounded

ROOT = Path(__file__).resolve().parent.parent
ICON = Path("/Users/ito_1/dev/yorimichi/app/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png")


def phone(bg, name, x, y, w, angle):
    """端末の枠つきの画面を、影つきで置く"""
    shot = Image.open(ROOT / f"assets/img/karimichi/{name}.webp").convert("RGB")
    h = int(w * shot.height / shot.width)
    pad = max(5, w // 40)
    frame = Image.new("RGB", (w + pad * 2, h + pad * 2), (58, 63, 71))
    frame.paste(rounded(shot.resize((w, h), Image.LANCZOS), w // 8), (pad, pad), rounded(shot.resize((w, h)), w // 8))
    frame = rounded(frame, w // 7).rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x + 14, y + 30, x + w + 14, y + h + 30), w // 7, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    bg.paste(sh, (0, 0), sh)
    bg.paste(frame, (x, y), frame)


def main(out=None, label="App Store で公開中"):
    bg = Image.new("RGB", (W, H), INK)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W * .5, -H * .5, W * 1.3, H * .8), fill=(*YELLOW, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg.paste(glow, (0, 0), glow)

    phone(bg, "map", 800, 70, 230, 6)
    phone(bg, "photo", 640, 150, 230, -5)

    d = ImageDraw.Draw(bg)
    x = 70
    im = rounded(Image.open(ICON).convert("RGB").resize((84, 84), Image.LANCZOS), 19)
    bg.paste(im, (x, 70), im)
    d.text((x + 104, 78), "かりみち", font=ImageFont.truetype(BOLD, 40), fill=WHITE)
    d.text((x + 106, 128), "本の管理と、テーマで読む読書", font=ImageFont.truetype(MID, 22), fill=SUB)
    f = ImageFont.truetype(BOLD, 62)
    for i, (t, c) in enumerate([("読んで終わり、", WHITE), ("にしない。", YELLOW)]):
        d.text((x, 214 + i * 86), t, font=f, fill=c)
    fs = ImageFont.truetype(MID, 24)
    d.text((x, 420), "撮って抜き書き・読書の地図・背表紙の本棚", font=fs, fill=WHITE)
    d.text((x, 458), "会員登録なし・広告なし・記録は端末の中だけ", font=ImageFont.truetype(MID, 21), fill=SUB)
    fb = ImageFont.truetype(BOLD, 24)
    w = d.textlength(label, font=fb) + 44
    d.rounded_rectangle((x, 534, x + w, 580), 23, fill=YELLOW)
    d.text((x + 22, 542), label, font=fb, fill=INK)
    out = out or ROOT / "assets/img/og-karimichi.png"
    bg.save(out, optimize=True)
    print(out, Path(out).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
    main(ROOT / "content/note/images/karimichi_header.png", "App Store で配信開始")
    im = Image.open(ROOT / "content/note/images/karimichi_header.png")
    im.resize((1280, 672), Image.LANCZOS).crop((0, 1, 1280, 671)).save(ROOT / "content/note/images/karimichi_header.png", optimize=True)

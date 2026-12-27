"""TOP ページの共有画像（1200x630）を作る。SNS・LINE に貼ったときの絵。
使い方: python3 tools/og_top.py → assets/img/og-top.png"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from flags import KARIMAP_LIVE, KARIMICHI_LIVE

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 630
INK, YELLOW, WHITE, SUB = (22, 24, 29), (255, 194, 26), (255, 255, 255), (170, 176, 186)
BOLD = "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc"
MID = "/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc"
ICONS = [(Path("/Users/ito_1/dev/hunting-app/app/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png"), "かりべん", "公開中"),
         (Path("/Users/ito_1/dev/hunting-map/app/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png"), "かりまぷ", "公開中" if KARIMAP_LIVE else "準備中")]
if KARIMICHI_LIVE:
    ICONS.append((Path("/Users/ito_1/dev/yorimichi/app/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png"), "かりみち", "公開中"))


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


def icon(bg, path, x, y, size, angle):
    im = rounded(Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS), int(size * .225))
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x + 10, y + 26, x + size + 10, y + size + 26), int(size * .24), fill=(0, 0, 0, 190))
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    bg.paste(sh, (0, 0), sh)
    bg.paste(im, (x - (im.width - size) // 2, y - (im.height - size) // 2), im)


def main():
    bg = Image.new("RGB", (W, H), INK)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W * .48, -H * .55, W * 1.3, H * .7), fill=(*YELLOW, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg.paste(glow, (0, 0), glow)

    # 点線のルート（かりまぷの印）
    d = ImageDraw.Draw(bg)
    pts = [(640 + i * 14, 560 - int(70 * (i / 40) ** 1.3) - int(18 * __import__("math").sin(i / 4))) for i in range(41)]
    for i, (px, py) in enumerate(pts):
        if i % 2 == 0:
            d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 194, 26, 140))

    icon(bg, ICONS[0][0], 760, 120, 230, 8)
    icon(bg, ICONS[1][0], 940, 250, 190, -7)
    if len(ICONS) > 2:
        icon(bg, ICONS[2][0], 770, 370, 160, -4)

    d = ImageDraw.Draw(bg)
    x = 70
    d.text((x, 78), "KURUMI FACTORY · APPS", font=ImageFont.truetype(MID, 26), fill=YELLOW)
    f = ImageFont.truetype(BOLD, 76)
    for i, (t, c) in enumerate([("小さくて、", WHITE), ("ちゃんと使える", YELLOW), ("アプリを。", WHITE)]):
        d.text((x, 130 + i * 100), t, font=f, fill=c)
    fs = ImageFont.truetype(MID, 25)
    d.text((x, 452), "広告なし・登録なし・データは端末の中だけ", font=fs, fill=SUB)
    # アプリの名札
    y = 520
    for _, name, st in ICONS:
        fn = ImageFont.truetype(BOLD, 24)
        w = d.textlength(name, font=fn) + d.textlength(st, font=ImageFont.truetype(MID, 18)) + 52
        d.rounded_rectangle((x, y, x + w, y + 46), 23, fill=(38, 41, 48), outline=(70, 74, 82))
        d.text((x + 20, y + 8), name, font=fn, fill=WHITE)
        d.text((x + 32 + d.textlength(name, font=fn), y + 13), st, font=ImageFont.truetype(MID, 18),
               fill=YELLOW if st == "公開中" else SUB)
        x += w + 14
    out = ROOT / "assets/img/og-top.png"
    bg.save(out, optimize=True)
    print(out.relative_to(ROOT), out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()

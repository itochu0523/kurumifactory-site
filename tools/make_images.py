"""サイト用の画像を hunting-app の撮影画面から作る（WebP・幅 640px）。
使い方: python3 tools/make_images.py  （../hunting-app が隣にある前提）"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT.parent / "hunting-app"
RAW = APP / "docs" / "store" / "raw" / "iphone"
OUT = ROOT / "assets" / "img"

# 画面（撮影用ビルドの iPhone 6.9 型 1320x2868）→ 幅 640 の WebP
SCREENS = ["home", "plan", "zukan", "challenge", "promises", "steps", "step", "docs", "money", "quiz", "stats", "summary", "quiz_trap", "quiz_net", "quiz_gun1"]


def main():
    (OUT / "hunting").mkdir(parents=True, exist_ok=True)
    for name in SCREENS:
        im = Image.open(RAW / f"{name}.png").convert("RGB")
        im = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
        p = OUT / "hunting" / f"{name}.webp"
        im.save(p, "WEBP", quality=82, method=6)
        print(p.relative_to(ROOT), p.stat().st_size // 1024, "KB")
    # アプリのアイコン（角丸はCSSで付ける）
    icon = Image.open(APP / "app/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png").convert("RGB")
    icon.resize((256, 256), Image.LANCZOS).save(OUT / "kariben-icon.webp", "WEBP", quality=90)
    icon.resize((180, 180), Image.LANCZOS).save(OUT / "kariben-icon.png")
    # SNS で共有されたときの画像（note の見出し画像と同じ型、1200x630）
    for src, dst in (("01_introduction_header.png", "og-hunting.png"), ("04_roadmap_header.png", "og-roadmap.png")):
        Image.open(APP / "docs/note/images" / src).convert("RGB").resize((1200, 628), Image.LANCZOS).save(OUT / dst, optimize=True)
    print("icon / og ok")


if __name__ == "__main__":
    main()

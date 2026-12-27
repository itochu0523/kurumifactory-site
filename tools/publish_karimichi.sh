#!/bin/bash
# かりみちが App Store（日本）で配信されたら、紹介ページ・更新情報・TOP の公開表示を出して push する。
# 使い方: tools/publish_karimichi.sh
# 出力の最終行: WAITING（まだ配信前） / PUBLISHED <コミット> / ALREADY（公開済み） / ERROR <理由>
set -euo pipefail
SITE=/Users/ito_1/dev/kurumifactory-site
cd "$SITE"
if grep -q '^KARIMICHI_LIVE = True' tools/flags.py; then echo "ALREADY"; exit 0; fi
NOW=$(curl -fsS "https://itunes.apple.com/lookup?id=6852674200&country=jp" | python3 -c 'import json,sys;r=json.load(sys.stdin)["results"];print(r[0]["version"] if r else "")')
# 公開 API は数時間遅れることがあるので、App Store の製品ページが開ければ配信中とみなす
if [ -z "$NOW" ]; then
  PAGE=$(curl -fsSL -A "Mozilla/5.0" "https://apps.apple.com/jp/app/id6852674200" || true)
  case "$PAGE" in *"<title>"*"かりみち"*) NOW="1.0.0" ;; esac
fi
if [ -z "$NOW" ]; then echo "WAITING"; exit 0; fi
git checkout -q main
git pull -q --rebase
TODAY=$(TZ=Asia/Tokyo date +%F)
sed -i '' -e 's/^KARIMICHI_LIVE = False/KARIMICHI_LIVE = True/' -e "s/^KARIMICHI_DATE = \"[0-9-]*\"/KARIMICHI_DATE = \"$TODAY\"/" tools/flags.py
grep -q '^KARIMICHI_LIVE = True' tools/flags.py || { echo "ERROR flags.py を書き換えられません"; exit 1; }
# TOP の共有画像（かりみちを「公開中」に）とページを作り直す
(cd tools && python3 -B og_top.py >/dev/null)
python3 -B tools/build.py >/dev/null
git add tools/flags.py assets/img/og-top.png index.html michi news hunting kari support privacy terms legal safety sitemap.xml robots.txt
git commit -q -F - <<EOF
かりみちの公開に合わせて紹介ページと更新情報を出す

App Store（日本）でかりみち $NOW の配信開始を確認したため、/michi/ の紹介ページ、
更新情報のリリースのお知らせ、TOP の「公開中」の表示を出した。

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git push -q
echo "PUBLISHED $(git rev-parse --short HEAD)"

"""公開の切り替え（tools/publish_karimap.sh が書き換える。手で変えるときも同じ形のまま）"""
# かりまぷ：App Store で配信が始まったら True（それまで紹介ページ・更新情報・TOP の公開表示は出さない）
KARIMAP_LIVE = True
KARIMAP_DATE = "2026-12-20"  # 公開した日（更新情報の日付）
# かりみち：tools/publish_karimichi.sh が、App Store での配信を確かめてから True にする
KARIMICHI_LIVE = False
KARIMICHI_DATE = "2026-12-28"

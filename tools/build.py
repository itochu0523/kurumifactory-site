"""公式サイトの各ページを共通の枠（ヘッダー・フッター）で生成する。
使い方: python3 tools/build.py  （ページ本文は PAGES を編集）"""
from pathlib import Path

from lp import NOTE_HOME, X_HOME, INSTAGRAM_HOME, cta, stores, hub_panels, note_card, note_list, pager, rail, pages as lp_pages
from urllib.parse import quote
from taiken import pages as taiken_pages
from taiken import latest_block as taiken_block
from market import home
from kari import page as kari_page
from flags import KARIMAP_LIVE, KARIMAP_DATE, KARIMICHI_LIVE, KARIMICHI_DATE

ROOT = Path(__file__).resolve().parent.parent
BRAND = "Kurumi Factory"
MAIL = "support@kurumifactory.com"
UPDATED = "2026年12月30日"
# アクセス計測（Cookie なし・自前。管理画面は伊藤さんのみ）。空なら計測を入れない。
# ローカル確認は KF_STATS=http://localhost:8787 python3 tools/build.py
import os
STATS = os.environ.get("KF_STATS", "https://kf-insights.kurumifactory-insights.workers.dev")
APP = "かりべん"  # アプリ名（2026-11-23 決定）
APP_DESC = "狩猟免許・猟銃講習の問題集"
APP2 = "かりまぷ"  # 2 本目：狩猟の地図・記録（2026-12 審査に出す）
APP3 = "かりみち"  # 3 本目：本の管理・テーマで読む読書
APP4 = "かりたす"  # 予定とタスク（審査に出す準備中。紹介ページはまだ出さない）
PRICE = "¥800"  # 買い切りの価格（どちらのアプリも同じ）


# 更新情報（新しいものを上に追加する）。tag: release / update / fix / info
NEWS = [
    ("2026-12-23", "update", "かりまぷ", "バージョン 1.2 を公開しました。記録に狩猟・猟場散策・登山・散歩のタグを付けられるようになり、出かけた日数や道のりを年度ごとに見られる「まとめ」と、過去の記録を地図の線やことばから探す機能を追加しました。線の色は見やすくなり、6色から選べます。地図の種類を切り替えたときに、地図が灰色のままになることがある不具合も直しました。<a href=\"/map/\">かりまぷの紹介 →</a>"),
    ("2026-12-21", "update", "かりまぷ", "バージョン 1.1 を公開しました。地図の種類に、林道や山道がわかりやすい等高線つきの「OpenStreetMap」を追加しました。地図を保存しておけば、山の中の圏外でも見られます。<a href=\"/map/\">かりまぷの紹介 →</a>"),
    ("2026-12-13", "info", "", "「安心への取り組み」のページを公開しました。会員登録なし・追跡なし・学習記録は端末の中だけ、という作りを、くわしくご説明しています。<a href=\"/safety/\">安心への取り組み →</a>"),
    ("2026-12-09", "update", "かりべん", "バージョン 1.2 を公開しました。試験の予定日から逆算して今日の目標と問題を決める「学習プラン」、今週の達成やがんばりの記録、毎日の勉強の通知を追加しました。"),
    ("2026-12-07", "update", "かりべん", "バージョン 1.1 を公開しました。狩猟鳥獣46種の鳥獣図鑑、60秒で答える鳥獣チャレンジ、はじめての人へ「7つの約束」を追加し、狩猟免許の問題は676問になりました。"),
    ("2026-12-01", "release", "かりべん", "iPhone・iPad 版を App Store で公開しました。基本は無料、全部使うなら買い切り ¥800 です。Android 版は準備中です。"),
    ("2026-11-29", "update", "", "サイトのデザインを新しくしました。アプリの画面と機能を、くわしくご紹介しています。"),
    ("2026-11-29", "info", "かりべん", "iPhone・iPad 版を App Store の審査に提出しました。公開したら、ここでお知らせします。"),
    ("2026-11-19", "info", "", "公式サイトを公開しました。狩猟アプリは iPhone・iPad・Android 向けに準備中です。"),
]
if KARIMAP_LIVE:
    NEWS.insert(0, (KARIMAP_DATE, "release", "かりまぷ", "狩猟の地図・記録アプリ「かりまぷ」の iPhone・iPad 版を App Store で公開しました。銃猟できる時間の残り、歩いた道すじ、ルート、実包の帳簿まで。安全に関わる機能はずっと無料、全部使うなら買い切り ¥800 です。<a href=\"/map/\">かりまぷの紹介 →</a>"))
if KARIMICHI_LIVE:
    NEWS.insert(0, (KARIMICHI_DATE, "release", "かりみち", "本の管理と、テーマで読む読書のアプリ「かりみち」の iPhone・iPad 版を App Store で公開しました。ページを撮って指でなぞれば抜き書きに、読んだ道のりは「読書の地図」に。書斎とメモはずっと無料、全部使うなら買い切り ¥800 です。<a href=\"/michi/\">かりみちの紹介 →</a>"))
TAG_LABEL = {"release": "リリース", "update": "アップデート", "fix": "修正", "info": "お知らせ"}
NEWS.sort(key=lambda n: n[0], reverse=True)  # 日付の新しい順（同じ日は上に書いた順のまま）


def news_list(items):
    rows = []
    for date, tag, app, text in items:
        y, m, d = date.split("-")
        app_html = f'<span class="app">{app}</span>' if app else ""
        rows.append(f'<li><time datetime="{date}">{y}年{int(m)}月{int(d)}日</time>'
                    f'<div><span class="tag tag-{tag}">{TAG_LABEL[tag]}</span>{app_html}<div>{text}</div></div></li>')
    return '<ul class="news">' + "".join(rows) + "</ul>"


# ページごとの共有画像（SNS・チャットに貼ったときの絵）。無いページはアプリ紹介の絵
OG = {"/": "og-top.png", "/hunting/": "og-hunting.png", "/map/": "og-karimap.png", "/michi/": "og-karimichi.png"}


def phone(name, cls="", alt="", d="hunting"):
    eager = cls in ("back", "front")  # 最初に見える画面はすぐ読む
    """端末の枠つきの画面（assets/img/<d>/<name>.webp、640x1391。かりまぷは d="karimap"）"""
    return (f'<div class="phone {cls}"><img src="/assets/img/{d}/{name}.webp" width="640" height="1391" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async" alt="{alt}"></div>')


STORES = stores("hunting_hero")
# iPhone の Safari で、アプリ紹介のページの上に「入手」の帯を出す（Apple の標準機能）
APP_BANNER = '\n<meta name="apple-itunes-app" content="app-id=6839119812">'
APP2_BANNER = '\n<meta name="apple-itunes-app" content="app-id=6849407191">'
APP3_BANNER = '\n<meta name="apple-itunes-app" content="app-id=6852674200">'


# CSS を変えたら URL も変わるように（古い見た目が残らないよう、中身の指紋を付ける）
import hashlib
CSS_V = hashlib.md5((ROOT / "assets" / "site.css").read_bytes()).hexdigest()[:8]


def head(eyebrow, title, lead):
    """ページ上部の帯（見出し）"""
    return f'''<!--BAND--><div class="wrap page-head"><span class="eyebrow">{eyebrow}</span><h1>{title}</h1><p class="lead">{lead}</p></div><!--/BAND-->'''


def layout(title, desc, body, path):
    t = f"{title}｜{BRAND}" if title != BRAND else BRAND
    band = ""
    if body.startswith("<!--BAND-->"):
        band, body = body[len("<!--BAND-->"):].split("<!--/BAND-->", 1)
        band = f'<section class="band">{band}</section>'
    og = OG.get(path, "og-hunting.png")
    return f"""<!doctype html>
<html lang="ja"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{desc}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="https://kurumifactory.com{quote(path)}"><meta property="og:type" content="website">
<meta property="og:image" content="https://kurumifactory.com/assets/img/{og}"><meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">{APP_BANNER if path.startswith("/hunting/") else (APP2_BANNER if path.startswith("/map/") else (APP3_BANNER if path.startswith("/michi/") else ""))}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
<script src="/assets/theme.js"></script>
<script src="/assets/pager.js" defer></script>
{f'<script src="{STATS}/t.js" defer></script>' if STATS else ""}
</head><body>
<header><div class="wrap"><a class="brand" href="/"><img src="/assets/favicon.svg" alt="">{BRAND}</a>
<div class="head-right"><nav>{nav(path)}</nav>
<button id="theme-btn" class="theme-btn" type="button"><span class="icon">🌓</span><span class="label">自動</span></button></div></div></header>
{band}
<main><div class="wrap">
{body}
</div></main>
<footer><div class="wrap"><a href="/kari/">かりシリーズ</a><a href="/news/">更新情報</a><a href="/support/">サポート</a><a href="/safety/">安心への取り組み</a><a href="/privacy/">プライバシーポリシー</a><a href="/terms/">利用規約</a><a href="/legal/">特定商取引法に基づく表記</a><a href="{NOTE_HOME}" target="_blank" rel="noopener">note</a><a href="{X_HOME}" target="_blank" rel="noopener me">X</a><a href="{INSTAGRAM_HOME}" target="_blank" rel="noopener me">Instagram</a>
<p>&copy; 2026 {BRAND}</p></div></footer>
</body></html>
"""



def nav(path):
    """ヘッダーのメニュー。今いるページのタブに印（体験日記は /hunting/taiken/ 以下）"""
    items = [("/hunting/", "狩猟アプリ"), ("/hunting/taiken/", '<span class="wide">狩猟免許</span>体験日記'),
             ("/news/", "更新情報"), ("/support/", "サポート")]
    here = "/hunting/taiken/" if path.startswith("/hunting/taiken/") else ("/hunting/" if path.startswith("/hunting/") else path)
    return "".join(f'<a href="{u}"{" aria-current=page" if u == here else ""}>{l}</a>' for u, l in items)


PAGES = {
"/": ("Kurumi Factory", "狩猟免許の勉強アプリ「かりべん」ほか、小さくて使いやすいアプリをつくる個人の工房。広告なし・登録なし・データは端末の中だけ。", home(f"""
{taiken_block()}
{note_card("intro")}
<h2 class="section-title">つくり方の約束</h2>
<div class="minis">
<div class="mini"><span class="ico">🔒</span><b>データは端末の中だけ</b><p>アカウント登録なし。学習記録や設定を外へ送りません。</p></div>
<div class="mini"><span class="ico">🚫</span><b>広告・サブスクなし</b><p>有料の機能は買い切り。月額料金はありません。</p></div>
<div class="mini"><span class="ico">📜</span><b>根拠を示す</b><p>内容のもとにした法令や公的資料を、画面に表示します。</p></div>
<div class="mini"><span class="ico">✉️</span><b>きちんとお返事</b><p>お問い合わせには、通常3営業日以内にお返事します。</p></div>
</div>
<p><a href="/safety/">預からないから、漏れようがない。安心への取り組み →</a></p>
<h2 class="section-title">更新情報</h2>
{news_list(NEWS[:3])}
<p><a href="/news/">すべての更新情報 →</a></p>
<h2 class="section-title">お問い合わせ</h2>
<p>ご質問・不具合のご報告は <a href="/support/">サポート</a> からどうぞ。</p>
""")),
"/hunting/": (APP, "狩猟免許試験と猟銃等講習会の考査対策アプリ。狩猟免許676問・猟銃講習759問、試験日から逆算する学習プラン、鳥獣図鑑と鳥獣チャレンジ、ひっかけと数字のまとめ、合格予想の分析、取得までの手続きと期限の通知まで。", f"""
<!--BAND-->
<div class="wrap hero">
<div class="hero-text">
<span class="eyebrow"><img src="/assets/img/kariben-icon.webp" width="44" height="44" alt="">{APP}｜{APP_DESC}</span>
<h1>狩猟免許、<br><em>取るまで迷わない。</em></h1>
<p class="lead">試験の勉強から、猟銃の所持許可・狩猟者登録の手続きまで。<br>「何を覚えるか」と「いつまでに何をするか」を、このアプリひとつで。</p>
{STORES}
<p class="muted">iPhone・iPad 版を公開しました。Android 版は準備中です。公開したら<a href="/news/">更新情報</a>でお知らせします。</p>
<div class="hero-stats">
<div><b>676<small>問</small></b><span>狩猟免許（3択）</span></div>
<div><b>759<small>問</small></b><span>猟銃講習（○×）</span></div>
<div><b>210<small>項目</small></b><span>体系まとめ</span></div>
<div><b>24<small>手順</small></b><span>取得ロードマップ</span></div>
</div>
</div>
<div class="hero-phones">{phone("steps", "back", "取得ロードマップの画面")}{phone("home", "front", "ホーム画面。次にやることと進み具合")}</div>
</div>
<!--/BAND-->
{rail("/hunting/")}

<h2 class="section-title">こんな方に</h2>
<ul class="checks">
<li>狩猟免許（わな猟・網猟・第一種／第二種銃猟）の試験を受ける方</li>
<li>猟銃等講習会（初心者講習）の考査を受ける方</li>
<li>免許の申請から猟銃の所持許可、狩猟者登録までの流れと期限を整理したい方</li>
</ul>

<h2 class="section-title">できること</h2>
<div class="features">
<section class="feature">
<div><span class="f-kicker">取得ロードマップ・無料</span>
<h3>免許から狩猟者登録まで、<br>24の手順を順番に。</h3>
<p>狩猟免許 → 銃の所持許可 → 狩猟者登録 → 猟期。やることが多く、順番も期限もわかりにくい手続きを一本の道にしました。</p>
<ul><li>ホームに「次にやること」を大きく表示</li><li>手順ごとに窓口・費用の目安・コツ・根拠の条文</li><li>受ける免許を選ぶと、あなたに必要な手順だけに</li></ul></div>
<div class="f-shot">{phone("steps", "", "取得ロードマップの画面")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">学習プラン・無料</span>
<h3>試験日から逆算して、<br>今日やることが決まる。</h3>
<p>試験の予定日を入れると、残りの期間を「基礎づくり → 苦手つぶし → 仕上げ」に分け、今日の目標の数を毎日決めます。間違えた問題、復習の時期が来た問題、苦手な分野から、今日の分をまとめて出題。</p>
<ul><li>今週の達成・連続日数・12週間の記録・達成バッジ</li><li>決めた時刻に1日1回、勉強の通知（端末の中だけで予約）</li></ul></div>
<div class="f-shot">{phone("plan", "", "学習プランの画面。全体のながれと今日の目標")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">書類のチェック</span>
<h3>用意する書類を、<br>チェックで管理。</h3>
<p>診断書・住民票・写真など、手順ごとに必要な書類をそろえた順にチェック。時間のかかる書類には「早めに」の印が付きます。</p>
<ul><li>都道府県や警察署で求められた書類は、自分で足せる</li><li>そろった数がひと目でわかる</li></ul></div>
<div class="f-shot">{phone("step", "", "手順の詳しい画面と書類のチェック")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">費用と期限</span>
<h3>手数料・狩猟税の目安と、<br>期限の通知。</h3>
<p>受験料・許可の手数料・狩猟税などの目安を一覧に。試験日や許可の日を入れると、法令どおりに期限を計算します。</p>
<ul><li>30日前・7日前・当日に通知</li><li>計算のもとにした条文を表示</li></ul></div>
<div class="f-shot">{phone("money", "", "費用と期限の画面")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">問題演習</span>
<h3>狩猟免許676問・<br>猟銃講習759問。</h3>
<p>法令・猟具・鳥獣・保護管理・安全を分野別に。受ける免許に合わせて出題し、すべての問題に、もとにした条文や公的資料を表示します。</p>
<ul><li>模擬試験と、本番と同じ50問・60分の模擬考査</li><li>間違えた問題・苦手な問題だけを解き直し</li></ul></div>
<div class="f-shot">{phone("quiz", "", "問題と解説、根拠の条文")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">鳥獣図鑑・46種</span>
<h3>狩猟鳥獣を、<br>図鑑で覚える。</h3>
<p>狩猟鳥獣46種（鳥26・獣20）と、間違えやすい36種。見分けのポイント、1日に捕れる数の上限、オスに限る・捕獲禁止の地域などの注意を、根拠の条文や環境省の資料といっしょに。</p>
<ul><li>間違えやすい相手を押すと、その鳥獣のページへ</li><li>鳥獣の問題も76問追加</li></ul></div>
<div class="f-shot">{phone("zukan", "", "鳥獣図鑑。マガモのページ")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">鳥獣チャレンジ</span>
<h3>60秒で、<br>狩猟鳥獣を即答。</h3>
<p>名前を見て「狩猟鳥獣」か「ちがう」かを、すばやく答えるゲーム。「どっちが狩猟鳥獣？」「1日いくつまで？」もあります。まちがえた鳥獣は、そのまま図鑑で確認。</p>
<ul><li>自己ベストとコンボを記録</li><li>無料でも1日1回あそべます</li></ul></div>
<div class="f-shot">{phone("challenge", "", "鳥獣チャレンジの画面")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">はじめての人へ・無料</span>
<h3>狩猟は、<br>管理がいちばん大事。</h3>
<p>銃は自分で基準に合った設備に。実包は銃と一緒にしまわない。わなには表示を付けて毎日見回る。これから始める方に知ってほしい「7つの約束」を、根拠の条文と関係する問題つきでまとめました。</p></div>
<div class="f-shot">{phone("promises", "", "7つの約束の画面")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">体系まとめ・210項目</span>
<h3>まぎらわしい数字を、<br>並べて覚える。</h3>
<p>「30日と14日」「3年・10年・20年」。試験でねらわれる数字を並べて比べる章と、ひっかけ注意つきの要点まとめ。答えを隠して暗記チェックもできます。</p></div>
<div class="f-shot">{phone("summary", "", "まぎらわしい数字のまとめ")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">分析とグラフ</span>
<h3>合格予想と、<br>苦手がわかる。</h3>
<p>合格予想、毎日の学習量、正答率の推移、分野ごとの正答率。苦手な論点のランキングから、そこだけをまとめて解き直せます。</p></div>
<div class="f-shot">{phone("stats", "", "学習の分析とグラフ")}</div>
</section>
</div>
<div class="minis">
<div class="mini"><span class="ico">📜</span><b>すべての問題に根拠</b><p>条文（例: 鳥獣法 第40条）や公的資料を表示。条文と自動で照らし合わせて確認しています。</p></div>
<div class="mini"><span class="ico">📴</span><b>オフラインで使える</b><p>電波のない山の中でも勉強できます。</p></div>
<a class="mini link" href="/safety/"><span class="ico">🔒</span><b>登録なし・追跡なし</b><p>アカウントは要りません。記録は端末の中だけ。くわしく →</p></a>
</div>

<h2 class="section-title">試験別の対策（例題つき）</h2>
{hub_panels()}

<h2 class="section-title">note でも読めます</h2>
<p class="section-lead">試験対策のコツや、取得までの手続きを note にも書いています。</p>
{note_list()}

<div class="safe-strip"><b>🔒 会員登録なし・追跡なし・広告なし。</b>学習記録は端末の中だけに保存し、当方のサーバーには送りません。<a href="/safety/">安心への取り組み →</a></div>
<h2 class="section-title">無料版と有料版</h2>
<p>まずは無料でお試しいただけます。気に入っていただけたら、買い切りですべての機能が使えます。<b>月額料金（サブスクリプション）や広告はありません。</b></p>
<table class="compare">
<thead><tr><th></th><th>無料</th><th>すべて使える（買い切り ¥800）</th></tr></thead>
<tbody>
<tr><th>問題</th><td>分野ごとに20問まで</td><td class="paid">全1,435問</td></tr>
<tr><th>模擬試験・模擬考査</th><td>それぞれ1回</td><td class="paid">何度でも</td></tr>
<tr><th>体系まとめ</th><td>各試験の最初の1章</td><td class="paid">全7章（まぎらわしい数字の章を含む）</td></tr>
<tr><th>鳥獣図鑑</th><td>一覧（名前と区分）</td><td class="paid">見分け・上限・注意まで</td></tr>
<tr><th>鳥獣チャレンジ</th><td>1日1回</td><td class="paid">何度でも</td></tr>
<tr><th>学習プラン・毎日の通知</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>7つの約束・サポート</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>分析とグラフ</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>取得までのやること・期限の通知</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>問題の追加・法令改正への対応</th><td>無料の範囲に反映</td><td class="paid">すべてに反映（追加料金なし）</td></tr>
</tbody>
</table>
<p class="muted">購入は App Store / Google Play を通して行います。機種変更や再インストールのあとは、アプリの「購入を復元する」で、もう一度お支払いせずに使えます。</p>

<h2 class="section-title">サポートについて</h2>
<p>個人で作っているアプリだからこそ、一人ひとりのお問い合わせにきちんとお返事します。</p>
<ul class="checks">
<li><b>メールでのお問い合わせ</b>に、通常3営業日以内にお返事します（<a href="mailto:{MAIL}">{MAIL}</a>）</li>
<li><b>問題の誤りのご指摘</b>は、根拠の条文と照らして確認し、アップデートで修正します</li>
<li><b>法令の改正</b>があったときは、問題・まとめ・手続きの内容を見直して更新します</li>
<li><b>購入のトラブル</b>は「購入を復元する」と、ストアの窓口のご案内でサポートします</li>
<li>よくある質問は<a href="/support/">サポートページ</a>にまとめています</li>
</ul>

<h2 class="section-title">もとにしている公的な情報</h2>
<p class="muted">問題と解説は、次のような法令・公的資料をもとに、独自の文章で作成しています。</p>
<ul class="links">
<li><a href="https://laws.e-gov.go.jp/" rel="noopener">e-Gov 法令検索</a>（鳥獣保護管理法・銃刀法・火薬類取締法など）</li>
<li><a href="https://www.env.go.jp/nature/choju/docs/docs5/docs5-hanbetu.pdf" rel="noopener">環境省「狩猟鳥獣の見分け方」</a></li>
<li><a href="https://www.env.go.jp/nature/choju/capture/pdf/pdf4-1.pdf" rel="noopener">環境省「捕獲従事者研修テキスト」</a></li>
<li><a href="https://www.npa.go.jp/laws/notification/seian/hoan/hoantsutatu2/20_ryojyukousa.pdf" rel="noopener">警察庁「猟銃等講習会における考査の運用要領」</a></li>
</ul>

<h2 class="section-title">ご注意</h2>
<p class="muted">本アプリは公式の試験問題ではありません。試験の合格や許可の取得を保証するものではありません。法令は改正されることがあるため、受験・申請の前に必ず各都道府県・警察署の最新情報をご確認ください。</p>
<p class="muted"><a href="/privacy/">プライバシーポリシー</a>　<a href="/terms/">利用規約</a></p>

{taiken_block()}
<h2 class="section-title">このアプリの更新情報</h2>
{news_list([n for n in NEWS if n[2] in ("", APP)][:5])}
<p><a href="/news/">すべての更新情報 →</a></p>
{pager("/hunting/")}
"""),
"/safety/": ("安心への取り組み", f"{APP}は会員登録なし・広告なし・追跡なし。学習記録は端末の中だけに保存し、当方のサーバーには送りません。預かっていないから、当方から漏れることはありません。", f"""
{head("SAFETY", "預からないから、<br>漏れようがない。", f"{APP}は、会員登録なし・広告なし・追跡なし。あなたの学習記録は、あなたの端末の中にだけあります。")}
<div class="safe-big">
<div><span class="ico">🙅</span><b>会員登録なし</b><p>名前もメールアドレスも、パスワードも要りません。ダウンロードしたら、すぐに使えます。</p></div>
<div><span class="ico">👀</span><b>追跡なし・広告なし</b><p>利用状況の解析ツールも広告も、アプリに入れていません。何を解いたかを当方が見ることはありません。</p></div>
<div><span class="ico">📱</span><b>記録は端末の中だけ</b><p>正答率・苦手・学習プラン・試験日は、端末の中に保存します。当方のサーバーには送りません。</p></div>
</div>

<h2 class="section-title">なぜ、預からないのか</h2>
<div class="doc safe-doc">
<p>勉強の記録は、あなたが合格するためのものです。作り手の当方が持っている必要は、ありません。</p>
<p>持っていなければ、外に漏れることも、勝手に使われることもありません。だから{APP}は、はじめから<b>サーバーを持たない作り</b>にしました。会員登録がないのも、ログインの仕組みがないのも、そのためです。</p>
<p>狩猟免許や銃の所持許可は、住所や家族のこと、銃の保管場所など、人に知られたくない情報と隣り合わせの手続きです。だからこそ、勉強に使うアプリは、何も預からないのがいちばんだと考えています。</p>
</div>

<h2 class="section-title">あなたの端末の中にあるもの</h2>
<p class="section-lead">アプリが記録するのは、次のものだけです。すべて、あなたの端末の中に保存されます。</p>
<table class="compare safe-data">
<thead><tr><th>記録するもの</th><th>何のために</th></tr></thead>
<tbody>
<tr><th>解いた問題と、正解・不正解</th><td>正答率、苦手な分野、合格予想、復習の時期を出すため</td></tr>
<tr><th>毎日の学習量</th><td>グラフ、連続日数、今週の達成を出すため</td></tr>
<tr><th>受ける免許・試験の予定日</th><td>学習プランと、今日の目標の数を決めるため</td></tr>
<tr><th>手続きのチェック・日付・自分で足した書類のメモ</th><td>取得までのやることと、期限の通知のため</td></tr>
<tr><th>通知の時刻、文字の大きさ、表示の色</th><td>あなたの使い方に合わせるため</td></tr>
<tr><th>購入済みかどうかの印</th><td>有料の機能を開くため（支払いの情報は含みません）</td></tr>
</tbody>
</table>
<p class="muted">名前・メールアドレス・電話番号・住所・位置情報・連絡先・写真は、アプリが求めることも、記録することもありません。</p>

<h2 class="section-title">アプリが外とやりとりするのは、この3つだけ</h2>
<p class="section-lead">どれも、あなたが自分でボタンを押したときだけです。</p>
<table class="compare safe-table">
<thead><tr><th>いつ</th><th>どこへ</th><th>当方に届くもの</th></tr></thead>
<tbody>
<tr><th>購入・購入の復元</th><td>Apple（App Store）</td><td>なし。支払いは Apple が処理し、カード情報やお名前は当方に届きません</td></tr>
<tr><th>サポートページを開く</th><td>このサイト（ブラウザで開きます）</td><td>サイトの閲覧数として数えます（個人は特定しません。<a href="#site">くわしく</a>）</td></tr>
<tr><th>メールで問い合わせる</th><td>あなたのメールアプリ</td><td>あなたが送信したメールだけ</td></tr>
</tbody>
</table>
<p class="muted">勉強の通知は、端末の中で予約する通知です。通知の内容が外に送られることはありません。</p>

<h2 class="section-title">App Store の表示も「データの収集なし」</h2>
<div class="safe-proof">
<p class="safe-quote">データの収集なし</p>
<p>App Store の{APP}のページの「プライバシー」の欄に、この表示があります。アプリが集めるデータを、デベロッパーが Apple に申告したものです。</p>
<p><a class="btn" href="https://apps.apple.com/jp/app/id6839119812" rel="noopener">App Store で確かめる</a></p>
</div>

<h2 class="section-title">アプリに入っている部品</h2>
<p class="section-lead">アプリは、いくつかの部品を組み合わせて作ります。{APP}に入っているのは、次の5つだけです。</p>
<div class="minis safe-parts">
<div class="mini"><span class="ico">💾</span><b>端末に保存する部品</b><p>学習の記録を、端末の中にしまいます。</p></div>
<div class="mini"><span class="ico">🔔</span><b>通知を予約する部品</b><p>勉強や期限の通知を、端末の中で予約します。</p></div>
<div class="mini"><span class="ico">🕒</span><b>時刻を合わせる部品</b><p>通知が、あなたの地域の時刻どおりに届くようにします。</p></div>
<div class="mini"><span class="ico">🍎</span><b>App 内課金の部品</b><p>Apple の購入画面を開きます。支払いは Apple が処理します。</p></div>
<div class="mini"><span class="ico">🔗</span><b>リンクを開く部品</b><p>サポートページやメールを、ブラウザやメールアプリで開きます。</p></div>
</div>
<p><b>利用状況の解析、広告、ログの送信、ログインの部品は入っていません。</b>使い方を記録して外へ送る仕組みは、どこにもありません。</p>

<h2 class="section-title">自分で確かめられます</h2>
<ul class="checks">
<li><b>機内モードにしても動きます。</b>購入以外のすべての機能が、電波がなくても使えます。山の中でも勉強できるのは、そのためです</li>
<li><b>iPhone の「App プライバシーレポート」</b>（設定 → プライバシーとセキュリティ）をオンにすると、アプリがどこと通信したかを確かめられます</li>
<li><b>アプリを削除すると、記録も消えます。</b>当方の手元には、もともと何も残っていません</li>
</ul>

<h2 class="section-title">正直にお伝えしておくこと</h2>
<div class="faq">
<details><summary>機種変更したら、記録は引き継げますか？</summary><p>今は引き継げません。記録を当方のサーバーに置いていないためです（引き継ぎの方法は準備中です）。購入は「購入を復元する」で、もう一度お支払いせずに使えます。</p></details>
<details><summary>iCloud のバックアップには入りますか？</summary><p>iPhone 本体のバックアップを使っている場合、アプリの記録もそのバックアップに含まれることがあります。これはあなたの Apple アカウントの中に保存されるもので、当方には届きません。</p></details>
<details><summary>ダウンロード数や売上は見ていますか？</summary><p>はい。Apple がまとめた件数（何件ダウンロードされたか、何件購入されたか）だけを見ています。誰がダウンロード・購入したかは、当方にはわかりません。</p></details>
<details><summary>問題の誤りを報告すると、何が送られますか？</summary><p>あなたのメールアプリが開き、問題の番号と文、端末の種類（iOS / Android）が入った下書きができます。送るかどうか、何を書くかは、あなたが決めます。アプリが勝手に送ることはありません。</p></details>
<details><summary>Android 版も同じですか？</summary><p>はい。準備中の Android 版も、会員登録なし・追跡なし・記録は端末の中だけ、の同じ作りです。購入は Google Play が処理します。</p></details>
<details><summary id="site">このサイトでは何か記録していますか？</summary><p>ページを良くするため、見られたページや、どこから来たかを数えています。Cookie などの識別子は使わず、IP アドレスも保存しないため、特定の人を追いかけることはできません。くわしくは<a href="/privacy/">プライバシーポリシー</a>をご覧ください。</p></details>
</div>

<h2 class="section-title">この方針を変えるときは</h2>
<div class="doc safe-doc">
<p>今後、機種変更での引き継ぎなどの機能を足すことがあっても、<b>あなたが自分で選んだときだけ</b>動く作りにします。黙って記録を送るようにはしません。</p>
<p>データの扱いを変えるときは、アップデートの前に、このページと<a href="/news/">更新情報</a>、<a href="/privacy/">プライバシーポリシー</a>でお知らせします。</p>
<p>わからないことがあれば、<a href="/support/#contact">サポート</a>からお気軽にどうぞ。通常3営業日以内にお返事します。</p>
</div>

<h2 class="section-title">安心して、まずは無料で</h2>
<p>基本は無料。全部使うなら<b>買い切り ¥800</b>。月額料金や広告はありません。</p>
{stores("safety")}
<p class="muted"><a href="/hunting/">{APP}のくわしい紹介</a>　<a href="/privacy/">プライバシーポリシー</a>　<a href="/support/">サポート</a></p>
"""),
"/news/": ("更新情報", f"{BRAND}のアプリのリリース・アップデート・修正のお知らせ。", f"""
{head("NEWS", "更新情報", "アプリのリリース、新しい機能、不具合の修正をお知らせします。")}
<div class="doc">{news_list(NEWS)}</div>
"""),
"/support/": ("サポート", f"{APP}のよくある質問とお問い合わせ先。", f"""
{head("SUPPORT", "サポート", "お困りのことがあれば、まずはよくある質問をご覧ください。お問い合わせには通常3営業日以内にお返事します。")}
<div class="minis">
<a class="mini link" href="#faq"><span class="ico">💬</span><b>よくある質問</b><p>購入・復元・通知・問題の誤りなど</p></a>
<a class="mini link" href="#contact"><span class="ico">✉️</span><b>メールで問い合わせる</b><p>{MAIL}</p></a>
<a class="mini link" href="/hunting/"><span class="ico">📱</span><b>アプリの紹介</b><p>{APP}の機能と料金</p></a>
<a class="mini link" href="#karimap"><span class="ico">🗺️</span><b>{APP2}のよくある質問</b><p>地図・記録・帳簿・購入</p></a>
</div>
<h2 class="section-title" id="faq">よくある質問</h2>
<div class="faq">
<details><summary>無料版と有料版の違いは？</summary><p>無料版は、問題が分野ごとに20問まで、模擬試験が1回、体系まとめが各試験の最初の1章です。買い切り（¥800）で、全問題・模擬試験の何度でも・まとめの全章が使えます。分析とグラフ、取得までのやること・期限の通知は無料でも使えます。月額料金や広告はありません。</p></details>
<details><summary>購入した機能が使えなくなりました。</summary><p>アプリの「設定 → 購入を復元する」を押してください。購入時と同じ Apple ID / Google アカウントでサインインしている必要があります。</p></details>
<details><summary>機種変更したとき、学習記録は引き継げますか？</summary><p>学習記録は端末の中だけに保存しているため、今は新しい端末に引き継げません（引き継ぎの機能は準備中です）。購入は「購入を復元する」で引き継げます。</p></details>
<details><summary>問題の内容が間違っている気がします。</summary><p>お手数ですが、問題の文章（またはスクリーンショット）を添えて、下記メールでお知らせください。根拠の条文と照らして確認し、修正します。</p></details>
<details><summary>この問題は本番の試験と同じですか？</summary><p>いいえ。公式の試験問題ではなく、法令・公的資料をもとに独自に作成した練習問題です。</p></details>
<details><summary>期限の通知が来ません。</summary><p>端末の「設定 → 通知」で、{APP} の通知が許可されているかご確認ください。</p></details>
<details><summary>返金してほしい。</summary><p>購入はストア（Apple / Google）を通して行われるため、返金は各ストアの窓口からお申し込みください。</p></details>
</div>
<h2 class="section-title" id="karimap">{APP2}（狩猟の地図・記録）のよくある質問</h2>
<div class="faq">
<details><summary>無料でどこまで使えますか？</summary><p>銃猟できる時間の表示、区域データのある所での区域の表示と近づいたときの知らせ、歩いた道すじの記録とメモ、県の区域データ、ハンターマップの見方（第1〜3章）、帳簿の記入、持ち物チェックは無料です。安全に関わる機能は、すべて無料にしています。</p></details>
<details><summary>買い切り（{PRICE}）で何が増えますか？</summary><p>GPX のルートの取り込み（1本目は無料）と書き出し、帳簿の印刷・PDF・CSV、ハンターマップの見方の第4〜6章と修了テスト、電波のない山のための地図の保存、県の位置図（PDF・写真）を地図に重ねる機能です。月額料金や広告はありません。</p></details>
<details><summary>区域の表示は正確ですか？</summary><p>区域の表示は参考です。区域データを配信している県は、まだありません。いまの版は、区域データが無い場所でも「区域の外・銃猟できる時間」と表示されることがあるため、この表示で判断しないでください（次の版で直します）。鳥獣保護区などは毎年見直されるため、出猟の前に、必ず県の最新の鳥獣保護区等位置図と告示、現地の標識で確かめてください。アプリの「設定」から、県の公式の位置図を探して開けます。</p></details>
<details><summary>自分の県の区域データがありません。</summary><p>区域データは県ごとに準備中です。それまでは、県が公開している鳥獣保護区等位置図（PDF）を保存し、「位置図を重ねる」で地図に重ねて使えます。</p></details>
<details><summary>記録中に電池がどれくらい減りますか？</summary><p>記録は 10m 動いたときだけ位置を残す省電力の作りです。山では電波を探して電池が減りやすいため、機内モードにしても記録は続けられます（地図は事前に保存しておくと安心です）。</p></details>
<details><summary>帳簿はそのまま警察署に出せますか？</summary><p>実包の帳簿（銃刀法 第10条の5の2）に書く項目を、種類ごとの表にして A4 で印刷・PDF にできます。帳簿の形式は決まっていませんが、受け付けるかどうかは所轄の警察署の判断です。はじめて使うときは、所轄の警察署に確かめてください。</p></details>
<details><summary>位置や記録は送られますか？</summary><p>送りません。位置・道すじ・メモ・帳簿は端末の中だけに保存します。くわしくは<a href="/privacy/#karimap">プライバシーポリシー</a>をご覧ください。</p></details>
<details><summary>機種変更したとき、記録は引き継げますか？</summary><p>アプリの「設定 → バックアップ」でファイルに書き出し、新しい端末で「バックアップから戻す」を使ってください。購入は「購入を復元する」で引き継げます。</p></details>
</div>
<h2 class="section-title" id="karimichi">{APP3}（本の管理・読書）のよくある質問</h2>
<div class="faq">
<details><summary>無料でどこまで使えますか？</summary><p>書斎（蔵書）、メモ、今年の記録とグラフ、取り込みと書き出し、テーマ 1 つとその読書の地図は無料です。写真の文字起こし（抜き書き・ノート）は 3 回まで試せます。買い切り（{PRICE}）で、文字起こしとテーマの数の制限がなくなり、過去の記録と読み終わりの予測、読書ノートの書き出しも使えます。月額料金や広告はありません。</p></details>
<details><summary>ほかの読書記録サービスから、本を移せますか？</summary><p>そのサービスで書き出した CSV ファイルを、アプリの「設定 → ほかの読書記録から取り込む」で選んでください。書き出しは、パソコンのブラウザからしかできないサービスもあります。</p></details>
<details><summary>機種変更したとき、記録は引き継げますか？</summary><p>iPhone の iCloud バックアップから新しい端末に戻すと、記録も戻ります。購入は「設定 → 買い切り → 購入を復元する」で引き継げます。</p></details>
<details><summary>本が見つかりません。</summary><p>書名の一部や著者名でも探せます。見つからない本は、手入力で追加できます。</p></details>
<details><summary>縦書きのページが読み取れません。</summary><p>縦書きの読み取りは iOS 26 以降で使えます。明るい所で、ページを平らにして真上から撮ると読み取りやすくなります。</p></details>
<details><summary>写真やメモは送られますか？</summary><p>送りません。文字の読み取りは端末の中で行い、記録も端末の中だけに保存します。くわしくは<a href="/privacy/#karimichi">プライバシーポリシー</a>をご覧ください。</p></details>
</div>
<h2 class="section-title" id="karitasu">{APP4}（予定とタスク）のよくある質問</h2>
<p class="muted">かりたすは公開準備中です。</p>
<div class="faq">
<details><summary>かりシリーズの記録が出てきません。</summary><p>各アプリをかりたすに対応した版に更新し、一度開いてください。それでも出ないときは、各アプリの「設定 → かりたすに渡す」と、かりたすの「ぽーたる」の切り替えが両方入っているかご確認ください。</p></details>
<details><summary>かりシリーズの記録を出さないようにできますか？</summary><p>できます。元のアプリの「設定 → かりたすに渡す」を切ると、渡したファイルが消え、かりたすを次に開いたときに未完了のタスクも外れます。かりたすの「ぽーたる」でアプリごとに切ることもできます（この場合、要約のファイルは残ります）。済みにしたタスクは、どちらの場合も残ります。</p></details>
<details><summary>元のアプリを削除したのに、かりたすに残っています。</summary><p>かりたすの「ぽーたる」で、そのアプリの切り替えを切ってください。要約のファイルも消したいときは、元のアプリを入れ直して「設定 → かりたすに渡す」を切ってから削除してください。</p></details>
<details><summary>無料でどこまで使えますか？</summary><p>タスク・お知らせ・かりシリーズとの連動・本人確認・控えの書き出しは、ずっと無料です。カレンダーの予定を並べる・書き込む、空き時間にまとめて入れる、くらしは、買い切り（{PRICE}）で使えます。</p></details>
<details><summary>Google カレンダーの予定は出せますか？</summary><p>出せます（買い切り）。端末の標準カレンダーに Google カレンダーを追加していれば表示されます。かりたすが Google のログイン情報を受け取ることはありません。</p></details>
</div>
<div class="contact band" id="contact">
<div><span class="eyebrow">CONTACT</span><p class="cta-title">メールでお問い合わせ</p>
<p>お使いの端末（例: iPhone 16）、OS のバージョン、アプリのバージョン、起きたことをお書き添えください。通常 3 営業日以内にお返事します。</p></div>
<a class="btn btn-y" href="mailto:{MAIL}">{MAIL}</a>
</div>
"""),
"/privacy/": ("プライバシーポリシー", f"{BRAND}のアプリとサイトにおける個人情報の取り扱い。", f"""
{head("PRIVACY", "プライバシーポリシー", "アプリとこのサイトでの、情報の取り扱いについて。")}
<article class="doc">
<p class="muted">最終更新: {UPDATED}</p>
<p>{BRAND}（以下「当方」）は、当方が提供するアプリ（以下「本アプリ」）およびこのサイトにおける利用者の情報を、以下のとおり取り扱います。</p>
<h2>1. 集める情報</h2>
<p>本アプリは、アカウント登録を必要とせず、氏名・メールアドレス・位置情報などの個人情報を当方のサーバーに送信しません。学習記録・タスク・設定は、利用者の端末の中にのみ保存されます。</p>
<h2>2. 購入について</h2>
<p>アプリ内の購入は Apple（App Store）または Google（Google Play）が処理します。当方はクレジットカード等の支払い情報を受け取りません。購入の有無の確認のため、ストアから購入記録（取引 ID 等）を受け取ることがあります。</p>
<h2>3. 通知</h2>
<p>期限のお知らせは、端末内で予約する通知（ローカル通知）を使います。通知の内容が外部に送られることはありません。</p>
<h2>4. 広告・解析</h2>
<p>本アプリは広告を表示せず、利用状況の解析ツールも組み込んでいません。</p>
<p>このサイトでは、より役に立つページにするため、当方が運用する計測の仕組み（Cloudflare 上で動作）で次の情報を記録しています: 見たページ、どのサイトやリンクから来たか（参照元・リンクに付けた印）、押したリンクの行き先（ストア・note など）、端末の種類と OS、国・地域、日時。</p>
<p>Cookie などの識別子は使わず、IP アドレスも保存しません。訪問者の数は、IP アドレスとブラウザの情報を日ごとに変わる秘密の値と混ぜた、元に戻せない短い印で数えます。この印は日をまたいで同じにならないため、特定の人を追いかけることはできません。記録は当方だけが見られ、第三者に提供せず、2 年で消去します。</p>
<h2 id="karimap">5. {APP2}（狩猟の地図・記録）について</h2>
<p><b>位置情報</b>：現在地の表示、区域の中かどうかの判定、道すじの記録に使います。位置・道すじ・メモ・写真・帳簿は端末の中だけに保存し、当方のサーバーにも第三者にも送りません。記録中に画面を消しても道すじを残すため、記録しているあいだだけバックグラウンドで位置を使います。</p>
<p><b>カメラ・写真</b>：紙の位置図を撮影したり、写真を選んで地図に重ねたりするときだけ使います。画像は端末の中だけに保存します。</p>
<p><b>地図の読み込み</b>：背景の地図は、各端末が国土地理院のサーバー（地理院タイル）から直接読み込みます。地図の画像を取りに行くため、国土地理院には通常のホームページの閲覧と同じく、IP アドレスと、表示している範囲の地図の番号が届きます。当方はこの通信を中継せず、内容を受け取りません。端末に保存する地図（圏外用）は、国土地理院が出典の記載だけで利用を認めている写真・陰影起伏図・標高タイルで、等高線は標高タイルからアプリが描いています。標準地図は表示のたびに読み込み、端末には保存しません。</p>
<p><b>OpenStreetMap の地図</b>：地図の種類で OpenStreetMap を選んだとき（または地図を保存するとき）は、当方の配信サーバー（Cloudflare 上で動作）から地図を読み込みます。配信サーバーには IP アドレスと、読み込む地図の範囲（地図ファイルのどの部分か）が届きます。現在地・記録・目印は送りません。配信サーバーは、取りに来た記録を保存しません。地図データは © OpenStreetMap contributors（ODbL）・Protomaps です。</p>
<p><b>県の区域データ</b>：県のデータを取りに行くとき、当方の配信サーバー（Cloudflare 上で動作）に、どの県のデータかが届きます。位置や記録は含みません。配信サーバーは、取りに来た記録を保存しません。</p>
<p><b>県の位置図を探す</b>：「県の公式の位置図を開く」を押したときだけ、ブラウザで検索のページを開きます。検索の言葉は県名と年度だけで、位置は含みません。</p>
<h2 id="karimichi">6. {APP3}（本の管理・テーマで読む読書）について</h2>
<p><b>記録</b>：書斎（本・評価・感想・タグ）・メモ・テーマは端末の中だけに保存し、当方のサーバーにも第三者にも送りません。</p>
<p><b>本の情報</b>：本の検索と書誌・表紙の取得は、端末から国立国会図書館サーチ・openBD などへ直接行います。検索の言葉や ISBN のほか、通常のホームページの閲覧と同じく IP アドレスが相手先に届きます。当方はこの通信を中継せず、内容を受け取りません。</p>
<p><b>カメラ・写真</b>：本のバーコードの読み取りと、本のページやノートの文字の読み取りに使います。文字の読み取りとまとめは端末の中で行い、写真も文字も外に送りません。</p>
<h2 id="karitasu">7. {APP4}（予定とタスク）について</h2>
<p><b>記録</b>：タスク・くらしの記録・設定は端末の中だけに保存し、当方のサーバーにも第三者にも送りません。このアプリが端末の外とやりとりするのは、購入と復元のときの Apple だけです。リンクを押したときは、ブラウザや App Store が開きます。</p>
<p><b>カレンダー</b>：許可を頂いたときだけ、端末の標準カレンダーの予定を読み、タスクと並べて表示します。タスクをカレンダーに入れる操作をしたときは、標準カレンダーに予定を書き込みます。Google や iCloud などのカレンダーに書き込んだ予定は、端末の設定に従って、そのカレンダーのサービスに同期されます。当方には届きません。</p>
<p><b>購入</b>：お支払いは Apple が処理します。カード情報やお名前は当方に届きません。購入済みかどうかは端末の中に保存します。</p>
<p><b>本人確認</b>：Face ID・Touch ID・パスコードによる確認は端末が行い、アプリが受け取るのは確認できたかどうかだけです。</p>
<p><b>控え</b>：利用者が書き出した控えのファイルは暗号化していません。保存先や送り先は利用者が選びます。</p>
<h2 id="series">8. かりシリーズのアプリどうしの受け渡し</h2>
<p>かりたすに予定や記録をまとめて表示するため、かりシリーズの各アプリは、次の要約だけを端末の中の共有の場所（Apple の App Group）に置きます。この場所を使えるのは、当方のかりシリーズのアプリだけです。受け渡しは端末の中だけで行い、当方のサーバーにも第三者にも送りません。この受け渡しは、かりたすの公開に合わせて出す、各アプリの対応版から始まります。いま公開中の版では行っていません。</p>
<table class="compare">
<thead><tr><th style="white-space:nowrap">アプリ</th><th>渡すもの</th><th>渡さないもの</th></tr></thead>
<tbody>
<tr><th style="white-space:nowrap">{APP}</th><td>免許・所持許可・狩猟者登録・報告の期限、猟期。「勉強の予定も渡す」を入れたときだけ、今日の目標の数・日ごとに解いた数・目標に届いた日・試験の予定日</td><td>どの問題を解いたか、正解・不正解、苦手な分野、書類のメモ</td></tr>
<tr><th style="white-space:nowrap">{APP2}</th><td>記録の日時・長さ・種類（狩猟・登山など）</td><td>位置・道すじ・距離・記録の名前・メモ・帳簿</td></tr>
<tr><th style="white-space:nowrap">かりみち</th><td>読み終えた本の題名と日、日ごとに読んだページ数</td><td>感想・評価・タグ・メモ・テーマ</td></tr>
</tbody>
</table>
<p>{APP}で誕生日を入れている場合、銃の所持許可の期限は法令により誕生日と同じ日付になるため、その日付が要約に含まれます。</p>
<p><b>止め方</b>：各アプリの「設定 → かりたすに渡す」で、いつでも切れます（はじめは入っています。{APP}の「勉強の予定も渡す」だけは、はじめは切れています。かりたすを入れていない場合も、要約は端末の中に置かれます）。切ると要約のファイルは消え、かりたすを次に開いたとき、取り込んだ未完了のタスクも外れます。かりたすで済みにしたものは、記録として残ります。</p>
<p><b>アプリを削除するとき</b>：シリーズのほかのアプリが端末に残っていると、要約のファイルも残ります。消したいときは、削除の前に「かりたすに渡す」を切ってください。シリーズのアプリをすべて削除すると、共有の場所も端末から消えます。</p>
<h2>9. お問い合わせで頂いた情報</h2>
<p>メールでお問い合わせいただいた場合、頂いたメールアドレスと内容は、返信と不具合の修正のためにのみ使い、第三者に提供しません（法令に基づく場合を除きます）。</p>
<h2>10. 変更</h2>
<p>内容を変更する場合は、このページでお知らせします。</p>
<h2>11. お問い合わせ先</h2>
<p>{BRAND}　<a href="mailto:{MAIL}">{MAIL}</a></p>
</article>
"""),
"/terms/": ("利用規約", f"{BRAND}のアプリの利用規約。", f"""
{head("TERMS", "利用規約", "アプリをお使いいただくときの約束ごとです。")}
<article class="doc">
<p class="muted">最終更新: {UPDATED}</p>
<p>この規約は、{BRAND}（以下「当方」）が提供するアプリ（以下「本アプリ」）の利用条件を定めるものです。本アプリを利用された時点で、この規約に同意したものとみなします。</p>
<h2>1. 本アプリの内容</h2>
<p>本アプリの問題・解説・まとめは、法令および公的資料をもとに当方が独自に作成した学習用の情報です。公式の試験問題ではなく、試験の合格や許可の取得を保証するものではありません。</p>
<h2>2. 法令の改正</h2>
<p>法令や手続きは改正されることがあります。受験・申請・狩猟の際は、必ず都道府県・警察署等の最新の情報をご確認ください。</p>
<p>地図アプリ（{APP2}）の区域の表示・知らせ・帳簿は、判断を助けるための参考の情報です。狩猟できる場所かどうかは、県の最新の鳥獣保護区等位置図・告示と現地の標識で、利用者ご自身が確かめてください。帳簿が提出先で受け付けられるかは、所轄の警察署の判断によります。</p>
<h2>3. 禁止事項</h2>
<p>本アプリの問題・文章・画像の無断転載、再配布、本アプリの改変・解析、その他法令に反する行為を禁止します。</p>
<h2>4. 有料機能</h2>
<p>有料機能の購入・返金は、各ストア（Apple / Google）の規約に従います。</p>
<h2>5. 免責</h2>
<p>当方は、本アプリの内容の正確さに努めますが、その完全性を保証しません。本アプリの利用によって生じた損害について、当方の故意または重大な過失による場合を除き、責任を負いません。</p>
<h2>6. 変更・終了</h2>
<p>当方は、本アプリの内容やこの規約を変更し、または提供を終了することがあります。</p>
<h2>7. 準拠法</h2>
<p>この規約は日本法に従って解釈されます。</p>
</article>
"""),
"/legal/": ("特定商取引法に基づく表記", f"{BRAND}のアプリの有料機能についての、特定商取引法に基づく表記。", f"""
{head("LEGAL", "特定商取引法に基づく表記", "アプリの有料機能（買い切り）についての表記です。")}
<article class="doc">
<p class="muted">最終更新: {UPDATED}</p>
<table class="spec">
<tr><th>販売業者</th><td>{BRAND}（個人事業）</td></tr>
<tr><th>運営責任者</th><td>伊藤 博章</td></tr>
<tr><th>所在地・電話番号</th><td>ご請求があれば、遅滞なく電子メールでお知らせします。下記のメールアドレスまでご連絡ください。</td></tr>
<tr><th>メールアドレス</th><td><a href="mailto:{MAIL}">{MAIL}</a>（通常 3 営業日以内にお返事します）</td></tr>
<tr><th>販売するもの</th><td>アプリの有料機能（買い切り）：{APP}「すべての機能」、{APP2}「すべての機能」、{APP3}「すべての機能」、{APP4}「すべての機能」（公開準備中）</td></tr>
<tr><th>販売価格</th><td>各 {PRICE}（税込）。アプリの購入画面に表示される価格が優先します。</td></tr>
<tr><th>価格以外にかかる費用</th><td>アプリのダウンロードや地図の読み込みにかかる通信料は、お客様のご負担です。</td></tr>
<tr><th>支払い方法</th><td>App Store（Apple）または Google Play（Google）の決済方法</td></tr>
<tr><th>支払い時期</th><td>各ストアの規約に従い、購入の操作をしたときに支払いが確定します。</td></tr>
<tr><th>引き渡し時期</th><td>購入の手続きが終わると、すぐに使えるようになります。</td></tr>
<tr><th>返品・キャンセル</th><td>デジタルの内容のため、購入後の返品・キャンセルはお受けしていません。返金は各ストアの窓口からお申し込みください（Apple: <a href="https://reportaproblem.apple.com/" target="_blank" rel="noopener">問題を報告</a>）。機種変更や再インストールのあとは、アプリの「購入を復元する」で、もう一度払わずに使えます。</td></tr>
<tr><th>動作環境</th><td>各ストアのアプリのページに記載の OS のバージョン</td></tr>
</table>
</article>
"""),
}

def m(name, cls="", alt=""):
    """かりまぷの画面（assets/img/karimap/）"""
    return phone(name, cls, alt, d="karimap")


# かりまぷの紹介ページ（KARIMAP_LIVE のときだけ出す）
KARIMAP_PAGE = (APP2, "猟場は、あなただけのもの。狩猟者のための地図・記録アプリ。銃猟できる時間の残りをひと目で。歩いた記録・ルート・持ち物・実包の帳簿まで。会員登録なし・記録は端末の中だけ。買い切りでアップデートは無料。", f"""
<!--BAND-->
<div class="wrap hero">
<div class="hero-text">
<span class="eyebrow"><img src="/assets/img/karimapu-icon.webp" width="44" height="44" alt="">{APP2}｜狩猟の地図・記録</span>
<h1>猟場は、<br>あなただけのもの。<br><em>地図も、記録も、<br>この1本で。</em></h1>
<p class="lead">狩猟者が、猟に出るたびに開くための地図アプリです。<br>銃猟できる時間の残り、歩いた道すじ、ルート、持ち物、実包の帳簿まで。<br>あなたが歩いた道すじは、あなたの iPhone の外へ出ません。</p>
{stores("map_hero", "appstore-map")}
<p class="muted">iPhone・iPad 版を公開しました。Android 版は準備中です。</p>
<p class="muted"><b>大切なお知らせ：</b>鳥獣保護区などの区域データは、まだどの県も配信していません。いまの版は、区域データが無い場所でも「区域の外・銃猟できる時間」と表示されることがあります。<b>この表示で判断せず、必ず県の最新の位置図と現地の標識で確かめてください。</b>次の版で表示を直します。このページの画面は、架空の見本の区域で撮ったものです。</p>
<div class="hero-stats">
<div><b>7<small>種</small></b><span>押すだけのマーク</span></div>
<div><b>18<small>項目</small></b><span>見方の講座</span></div>
<div><b>0<small>件</small></b><span>送る位置・道すじ</span></div>
<div><b>{PRICE}</b><span>買い切り・更新は無料</span></div>
</div>
</div>
<div class="hero-phones">{m("record", "back", "記録中の画面（見本の区域）")}{m("map", "front", "地図の画面（見本の区域）")}</div>
</div>
<!--/BAND-->

<section class="km-oath rv">
<span class="k">YOUR GROUND, YOUR SECRET</span>
<h2>あなたの猟場は、<br>あなただけのもの。</h2>
<p class="km-lead">獣が通る沢筋、わなを掛けた場所、何年も歩いてやっと見つけた一本の道。それは、あなたが山に通い続けて手に入れた財産です。かりまぷは、その場所を全力で守ります。</p>
<div class="km-vs">
<div class="km-share"><span class="km-tag">分かち合えるもの</span><b>技術</b><p>わなの掛け方、止め刺し、獲物の見分け方、安全の心得。腕を磨き合うことは、狩猟そのものを盛り上げます。</p></div>
<div class="km-keep"><span class="km-tag">分かち合わないもの</span><b>猟場</b><p>どこを歩き、どこで獲ったか。知られれば人が集まり、獣は場を変え、通い続けた場所は荒れていきます。それは共有ではなく、失うことです。</p></div>
</div>
<p class="km-lead">だから、かりまぷには<b>人と道すじを見せ合う仕組みを、あえて作りませんでした。</b></p>
<ul>
<li><b>会員登録がない</b><span>アカウントを作らないので、誰の記録かを結びつける場所がそもそもありません。</span></li>
<li><b>位置を受け取るサーバーがない</b><span>現在地・道すじ・メモ・マーク・帳簿を受け取る仕組みを、当方は持っていません。</span></li>
<li><b>解析・広告の部品を入れていない</b><span>知らないうちに外へ送られる道を、最初から塞いでいます。</span></li>
<li><b>外へ出すのは、あなたが選んだときだけ</b><span>バックアップや受け渡しは、あなたが GPX を書き出したときだけです。</span></li>
</ul>
<p class="km-note">地図の画像や区域のデータを読み込むときは、表示する範囲が配信元に届きます。現在地や記録は送りません。<a href="/privacy/#karimap">プライバシーポリシー →</a></p>
</section>

<section class="km-day rv">
<span class="k">THE MAIN APP</span>
<h2>猟に出る日は、かりまぷを開く。</h2>
<p>かりシリーズのなかで、狩猟者が<b>いちばん長く使うメインのアプリ</b>です。{APP}が免許を取るまでの相棒なら、かりまぷは免許を取ってから、猟を続けるかぎりの相棒。出猟の前の晩から、帰ってからの片付けまで、一日がこれひとつで回ります。</p>
<ol>
<li><em>前の晩</em><b>ルートと持ち物</b><span>家で引いたルートを取り込み、道のりを確かめる。持ち物リストで忘れ物をなくす。</span></li>
<li><em>山の中</em><b>いまの時間と場所</b><span>銃猟できる時間の残りを画面の上に。歩いた道すじとメモを残す。</span></li>
<li><em>帰ってから</em><b>帳簿と振り返り</b><span>撃った弾は帳簿へ。道のり・上り下り・残したマークで、次の猟を組み立てる。</span></li>
</ol>
</section>

<section class="km-show rv">
<span class="k">THE MAP</span>
<h2>山の中で、読める地図。</h2>
<p>等高線で尾根と谷が読める。家で引いたルートも、歩いた道すじも、同じ地図の上に。</p>
<div class="km-show-pair">
<figure><img src="/assets/img/karimap/ipad/01_map.webp" width="900" height="1200" loading="lazy" alt="地図の画面と、歩いた道すじ（見本の区域）"></figure>
<figure><img src="/assets/img/karimap/ipad/05_route.webp" width="900" height="1200" loading="lazy" alt="家で作ったルートを地図に重ねた画面"></figure>
</div>
</section>

<h2 class="section-title">できること</h2>
<div class="features">
<section class="feature">
<div><span class="f-kicker">銃猟できる時間・無料</span>
<h3>日の入りまで、<br>あと何分。</h3>
<p>日の出から日の入りまでの、銃猟できる時間の残りを、地図の上にいつも表示します。区域データを配信した県では、鳥獣保護区などの中かどうかも表示します（配信している県は、まだありません）。</p>
<ul><li>区域データのある所では、区域に近づくと振動と通知で知らせる（画面を消していても）</li><li>区域を押すと、その区域でできること・できないこと</li></ul></div>
<div class="f-shot">{m("map", "", "地図の画面（見本の区域）")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">ルート・1本目は無料</span>
<h3>家でルートを引き、<br>そのまま山へ。</h3>
<p>パソコンの地図サイトで猟場までの線を引き、GPX・KML・GeoJSON のファイルにして取り込むだけ。地図に線で表示し、道のりがすぐ分かります。区域データのある所では、通る区域とその長さも示します。</p>
<ul><li>国土地理院の地図サイトで引いた線や、他の地図アプリ・GPS 機器のファイルも読めます</li><li>地図を指で押して、その場で描くこともできます</li><li>ルートのファイルも端末の中だけ。どこへも送りません</li></ul></div>
<div class="f-shot">{m("route", "", "ルートを地図に表示した画面")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">省電力の記録とメモ・無料</span>
<h3>歩いた道すじと、<br>その場で気づいたこと。</h3>
<p>10m 動いたときだけ位置を残すので、電池の減りを抑えて一日記録できます。記録中は大きな「メモ」ボタン。足跡・フン・ぬた場などは押すだけで残せます。</p>
<ul><li>獲物・痕跡・わな・止め刺し・駐車・危険・メモの7種類のマーク</li><li>電波のない山でも記録できる</li></ul></div>
<div class="f-shot">{m("memo", "", "いまの場所にメモを残す画面")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">記録の詳細</span>
<h3>道のり・上り下り・<br>残したマークを一覧に。</h3>
<p>記録ごとに、道のり・時間・上り下りと、その日のメモ、残したマークを時刻つきで。積み重ねた記録が、あなただけの猟場の地図になります。</p>
<ul><li>歩いた記録は GPX で書き出し（買い切り）</li></ul></div>
<div class="f-shot">{m("detail", "", "記録の詳細の画面")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">実包の帳簿</span>
<h3>提出用の帳簿が、<br>その場の記入で仕上がる。</h3>
<p>銃刀法の施行規則（第87条）が求める項目に沿って、撃った・買ったをその場で記入。地図の「撃った」ボタンからも付けられます。繰り越し・受け入れ・払い出し・残数は自動で計算し、書きもれには印が付きます。</p>
<ul><li>実包の種類ごとの表を、提出用に A4 で印刷・PDF・CSV に（買い切り）</li><li>帳簿の様式は法令で決まっていないため、そのまま受け付けるかは所轄の警察署の判断です。はじめて使うときは確かめてください</li></ul></div>
<div class="f-shot">{m("ledger", "", "印刷用の帳簿の画面")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">見やすい地図</span>
<h3>山の中で、<br>読める地図。</h3>
<p>国土地理院の地図と航空写真を使います。等高線で尾根と谷が読め、境目が地形のどこを通るかが分かります。範囲を選んで端末に保存すれば、電波のない山でもそのまま見られます。</p>
<ul><li>ハンターマップ（鳥獣保護区等位置図）の見方を学べる講座つき。第1〜3章は無料</li><li>まだ区域データを配信していない県も、県の位置図（PDF）を地図に重ねて使えます（買い切り）</li></ul></div>
<div class="f-shot">{m("topic", "", "等高線で地形を読む講座の画面")}</div>
</section>
</div>
<div class="minis">
<div class="mini"><span class="ico">🎒</span><b>持ち物リスト</b><p>「銃猟（日帰り）」「わなの見回り」の見本から始めて、自分のリストに。狩猟者登録証・所持許可証・わなの標識など、法令で決まっている物には印。</p></div>
<div class="mini"><span class="ico">🗺️</span><b>県のハンターマップ</b><p>猟をする県を登録して、県の公式の位置図を開く。区域のデータは、準備のできた県から配信します（いまは 0 県）。</p></div>
<div class="mini"><span class="ico">📴</span><b>圏外に備える</b><p>範囲や県全体の地図を端末に保存。電波のない山でも見られます（買い切り）。</p></div>
<div class="mini"><span class="ico">📚</span><b>見方の講座</b><p>6章18項目。境目の読み方・等高線・現地での確かめ方と、修了テスト。</p></div>
</div>

<section class="km-gallery rv">
<span class="k">iPhone ・ iPad</span>
<h2>iPad なら、もっと大きな地図で。</h2>
<p class="muted">家で iPad を使ってルートを練り、山では iPhone で。どちらも同じアプリです（記録は端末ごとに保存）。</p>
<div class="km-strip">
<img src="/assets/img/karimap/ipad/01_map.webp" width="900" height="1200" loading="lazy" alt="地図の画面（見本の区域）">
<img src="/assets/img/karimap/ipad/05_route.webp" width="900" height="1200" loading="lazy" alt="家で作ったルートを地図に重ねる">
<img src="/assets/img/karimap/ipad/02_record.webp" width="900" height="1200" loading="lazy" alt="省電力の記録">
<img src="/assets/img/karimap/ipad/03_memo.webp" width="900" height="1200" loading="lazy" alt="その場でメモ">
<img src="/assets/img/karimap/ipad/04_detail.webp" width="900" height="1200" loading="lazy" alt="記録の詳細">
<img src="/assets/img/karimap/ipad/06_ledger.webp" width="900" height="1200" loading="lazy" alt="実包の帳簿">
<img src="/assets/img/karimap/ipad/08_topic.webp" width="900" height="1200" loading="lazy" alt="等高線で地形を読む">
<img src="/assets/img/karimap/ipad/07_learn.webp" width="900" height="1200" loading="lazy" alt="ハンターマップの見方">
<img src="/assets/img/karimap/ipad/09_plan.webp" width="900" height="1200" loading="lazy" alt="無料と買い切り">
</div>
</section>

<section class="km-forever rv">
<span class="k">BUY ONCE, HUNT FOR YEARS</span>
<h2>一度買えば、<br>猟を続けるかぎり。</h2>
<p>かりまぷは<b>サブスクリプションではありません。</b>買い切り {PRICE} を一度払えば、そのあとのアップデートはずっと無料。毎月の支払いを気にしながら使うアプリにはしません。</p>
<ul>
<li><b>法令の変更に合わせて</b><span>鳥獣保護区も告示も、毎年のように変わります。変わるたびに、アプリを合わせ続けます。</span></li>
<li><b>アップデートは無料</b><span>地図の種類や機能は、これからも増やしていきます。追加の支払いはいりません。</span></li>
<li><b>安全に関わるものは、ずっと無料</b><span>銃猟できる時間の表示と区域の知らせは、買わなくても使えます。</span></li>
<li><b>声を聞いて育てる</b><span>お問い合わせには通常3営業日以内にお返事。いただいた声で、画面と操作を磨きます。</span></li>
</ul>
<p class="km-sign">技術は分かち合い、猟場は守る。<br>これからも一緒に、狩猟を盛り上げていきましょう。</p>
</section>

<div class="safe-strip"><b>🔒 会員登録なし・追跡なし・広告なし。</b>位置・道すじ・メモ・帳簿は端末の中だけに保存し、当方のサーバーには送りません。<a href="/privacy/#karimap">プライバシーポリシー →</a></div>
<h2 class="section-title">無料と買い切り</h2>
<p>安全に関わる機能は、ずっと無料です。全部使うなら、買い切り {PRICE}。<b>月額料金（サブスクリプション）や広告はなく、アップデートは無料です。</b></p>
<table class="compare">
<thead><tr><th></th><th>無料</th><th>すべて使える（買い切り {PRICE}）</th></tr></thead>
<tbody>
<tr><th>銃猟できる時間・区域の知らせ</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>記録とメモ・7種類のマーク</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>県の区域データ</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>ルートの取り込み</th><td>1本まで</td><td class="paid">何本でも・GPX の書き出し</td></tr>
<tr><th>実包の帳簿</th><td>記入と手持ちの計算</td><td class="paid">A4 印刷・PDF・CSV</td></tr>
<tr><th>ハンターマップの見方</th><td>第1〜3章</td><td class="paid">全6章と修了テスト</td></tr>
<tr><th>地図の保存（圏外用）・位置図の重ね合わせ</th><td>—</td><td class="paid">使えます</td></tr>
<tr><th>持ち物チェック</th><td>使えます</td><td class="paid">使えます</td></tr>
</tbody>
</table>
<p class="muted">購入は App Store を通して行います。機種変更や再インストールのあとは、アプリの「購入を復元する」で、もう一度お支払いせずに使えます。</p>

<h2 class="section-title">ご注意</h2>
<p class="muted">区域の表示は参考です。鳥獣保護区などは毎年見直されます。出猟の前に、必ず県の最新の鳥獣保護区等位置図・告示と、現地の標識で確かめてください。銃猟できる時間は、日の出・日の入りの計算による目安です。GPS を記録しながら使うと、電池の減りが早くなることがあります。</p>
<p class="muted">地図：地理院タイル（国土地理院）。<a href="/support/#karimap">よくある質問</a>　<a href="/privacy/#karimap">プライバシーポリシー</a>　<a href="/terms/">利用規約</a></p>

<h2 class="section-title">狩猟免許の勉強は「{APP}」で</h2>
<p>姉妹アプリの{APP}は、狩猟免許・猟銃講習の問題集です。取得までの手続きと期限もまとめています。<a href="/hunting/">{APP}の紹介を見る →</a></p>

<h2 class="section-title">このアプリの更新情報</h2>
{news_list([n for n in NEWS if n[2] == APP2][:5])}
<p><a href="/news/">すべての更新情報 →</a></p>
""")
if KARIMAP_LIVE:
    PAGES["/map/"] = KARIMAP_PAGE


def mi(name, cls="", alt=""):
    """かりみちの画面（assets/img/karimichi/）"""
    return phone(name, cls, alt, d="karimichi")


# かりみちの紹介ページ（KARIMICHI_LIVE のときだけ出す）
KARIMICHI_PAGE = (APP3, "読んで終わり、にしない。ページを撮って指でなぞれば抜き書きに。問いに向けて本を読む順に並べ、読んだ道のりは「読書の地図」に。会員登録なし・広告なし・記録は端末の中だけの読書アプリ。", f"""
<!--BAND-->
<div class="wrap hero">
<div class="hero-text">
<span class="eyebrow"><img src="/assets/img/karimichi-icon.webp" width="44" height="44" alt="">{APP3}｜本の管理と、テーマで読む読書</span>
<h1>読んで終わり、<br><em>にしない。</em></h1>
<p class="lead">問いを立てて、本を読む順に並べ、最後に自分の答えを書く読書アプリです。<br>心に残った一節は、ページを撮って指でなぞるだけ。<br>読んだ道のりは、1 枚の「読書の地図」になります。</p>
{stores("michi_hero", "appstore-michi", play=False)}
<p class="muted">iPhone・iPad 版を公開しました。</p>
</div>
<div class="hero-phones">{mi("map", "back", "読書の地図の画面")}{mi("photo", "front", "撮ったページを指でなぞって一節を選ぶ画面")}</div>
</div>
<!--/BAND-->

<h2 class="section-title">できること</h2>
<div class="features">
<section class="feature">
<div><span class="f-kicker">撮って抜き書き・3回まで無料</span>
<h3>ページを撮って、<br>指でなぞるだけ。</h3>
<p>残したい一節を指でなぞると、そのまま抜き書きになります。列や行をまたいでも続けて選べます。写ったページ番号も読み取ります。</p>
<ul><li>縦書きの本も読めます（iOS 26 以降）</li><li>文字の読み取りは端末の中だけ。写真は外に送りません</li></ul></div>
<div class="f-shot">{mi("photo", "", "撮ったページを指でなぞって一節を選ぶ画面")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">読書の地図</span>
<h3>読んだ道のりが、<br>1 枚の地図になる。</h3>
<p>章が区間、本が駅。読んだところまで黄色い線がのびていきます。駅の横には、その本で残した一節。終点は「わたしの答え」です。</p>
<ul><li>画像にして、写真に保存したり送ったりできます</li></ul></div>
<div class="f-shot">{mi("map", "", "読書の地図の画面")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">テーマで読む・1つ目は無料</span>
<h3>問いを立てて、<br>順番に読む。</h3>
<p>狩猟・登山・ロープワーク・幕末・作家・AI などのシリーズから、すぐに始められます。章ごとのねらいと、次に読む本がひと目で分かります。</p>
<ul><li>自分でテーマを作ることもできます</li><li>2 つの時代や分野を比べて読む「比べるテーマ」</li></ul></div>
<div class="f-shot">{mi("theme", "", "テーマの画面。いま読んでいる本と章立て")}</div>
</section>
<section class="feature rev">
<div><span class="f-kicker">書斎・無料</span>
<h3>背表紙が並ぶ、<br>自分の本棚。</h3>
<p>読了・読書中・積読・読みたいを、背表紙の色で見分けられます。本はバーコードか、書名・著者名で探して追加します。</p>
<ul><li>上下巻や全巻ものは、ひと押しでまとめて並べられます</li><li>ほかの読書記録サービスで書き出した CSV を取り込めます</li></ul></div>
<div class="f-shot">{mi("shelf", "", "背表紙が並ぶ本棚の画面")}</div>
</section>
<section class="feature">
<div><span class="f-kicker">読書の記録・今年の分は無料</span>
<h3>読んだ量を、<br>グラフで振り返る。</h3>
<p>今年読んだ冊数とページをグラフで。買い切りなら、過去の年・月・週・全期間、積み上がりの曲線、よく読んだ著者、読み終わりの予測まで見られます。</p></div>
<div class="f-shot">{mi("stats", "", "読書の記録の画面。月ごとの冊数")}</div>
</section>
</div>
<div class="minis">
<div class="mini"><span class="ico">📝</span><b>ノートの文字起こし</b><p>手書きのノートを撮ると、文字にしてメモに。撮って抜き書きと合わせて 3 回まで無料。手書きは読み間違えることがあります。</p></div>
<div class="mini"><span class="ico">💬</span><b>メモ</b><p>心に残った一節と、読んで感じたことを、本に結び付けて残せます。</p></div>
<div class="mini"><span class="ico">📄</span><b>読書ノートの書き出し</b><p>テーマ 1 つ分のメモと答えを、1 冊の PDF に（買い切り）。</p></div>
<div class="mini"><span class="ico">💾</span><b>記録の書き出し</b><p>すべての記録をファイルに書き出して、控えを残せます。</p></div>
</div>

<div class="safe-strip"><b>🔒 会員登録なし・追跡なし・広告なし。</b>本棚・メモ・テーマは端末の中だけに保存し、当方のサーバーには送りません。<a href="/privacy/#karimichi">プライバシーポリシー →</a></div>
<h2 class="section-title">無料と買い切り</h2>
<p>本の管理とメモは、ずっと無料です。全部使うなら、買い切り {PRICE}。<b>月額料金（サブスクリプション）や広告はありません。</b></p>
<table class="compare">
<thead><tr><th></th><th>無料</th><th>すべて使える（買い切り {PRICE}）</th></tr></thead>
<tbody>
<tr><th>書斎（蔵書）・メモ</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>取り込みと書き出し</th><td>使えます</td><td class="paid">使えます</td></tr>
<tr><th>撮って抜き書き・ノートの文字起こし</th><td>合わせて3回まで</td><td class="paid">何度でも</td></tr>
<tr><th>テーマと読書の地図</th><td>テーマ1つまで</td><td class="paid">いくつでも</td></tr>
<tr><th>読書の記録</th><td>今年の分</td><td class="paid">過去の年・月・週・全期間</td></tr>
<tr><th>読み終わりの予測・読書ノートの PDF</th><td>—</td><td class="paid">使えます</td></tr>
</tbody>
</table>
<p class="muted">購入は App Store を通して行います。機種変更や再インストールのあとは、アプリの「購入を復元する」で、もう一度お支払いせずに使えます。</p>

<h2 class="section-title">ご注意</h2>
<p class="muted">本の情報は国立国会図書館サーチと openBD から取得します。ページ数などが載っていない本もあります。表紙はアプリが自動で作ったものを表示します。</p>
<p class="muted"><a href="/support/#karimichi">よくある質問</a>　<a href="/privacy/#karimichi">プライバシーポリシー</a>　<a href="/terms/">利用規約</a></p>

<h2 class="section-title">かりシリーズ</h2>
<p>取る（{APP}）、出る（{APP2}）、深める（{APP3}）。狩猟免許の勉強から、猟場の地図、読書まで、ひとつながりに使えます。<a href="/kari/">かりシリーズを見る →</a></p>

<h2 class="section-title">このアプリの更新情報</h2>
{news_list([n for n in NEWS if n[2] == APP3][:5])}
<p><a href="/news/">すべての更新情報 →</a></p>
""")
if KARIMICHI_LIVE:
    PAGES["/michi/"] = KARIMICHI_PAGE



PAGES["/kari/"] = kari_page()  # かりシリーズの親ページ
PAGES.update(lp_pages(APP))
PAGES.update(taiken_pages(cta(APP, c="taiken")))  # 体験記（記事があるときだけ）

for path, (title, desc, body) in PAGES.items():
    out = ROOT / "index.html" if path == "/" else ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(layout(title, desc, body.strip(), path), encoding="utf-8")
    print("生成", out.relative_to(ROOT))

# 検索エンジン向け（ページを足したら自動で載る）
urls = "".join(f"<url><loc>https://kurumifactory.com{quote(p)}</loc></url>" for p in PAGES)  # 日本語のタグ URL は % 表記に
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://kurumifactory.com/sitemap.xml\n", encoding="utf-8")
print("生成 sitemap.xml robots.txt")

"""TOP ページ（アプリのマーケット）。
大きな特集パネル → アプリのパネル一覧 → 次のアプリ（準備中）→ 約束・note・更新情報。
パネルを押すと詳細のシートが開く（JavaScript なしでも各アプリのページへ進める）。
アプリを足すときは APPS に 1 件足す。"""
from html import escape

from flags import KARIMAP_LIVE, KARIMICHI_LIVE
from lp import GO  # 計測リンクの入口を共通に

# アプリの台帳。status: live=公開中 / soon=準備中（中身は出さない）
APPS = [
    dict(key="kariben", name="かりべん", sub="狩猟免許・猟銃講習の問題集", icon="kariben-icon.webp",
         status="live", page="/hunting/", platforms="iPhone・iPad",
         shots=[("home", "ホーム"), ("plan", "学習プラン"), ("zukan", "鳥獣図鑑"), ("challenge", "鳥獣チャレンジ"), ("promises", "7つの約束"),
                ("steps", "取得ロードマップ"), ("quiz", "問題"), ("stats", "分析"), ("summary", "体系まとめ"),
                ("money", "費用と期限")],
         features=["狩猟免許 676問・猟銃講習 759問", "試験日から逆算する学習プランと毎日の通知", "狩猟鳥獣46種の図鑑と、60秒の鳥獣チャレンジ", "50問・60分の模擬考査", "まぎらわしい数字を並べて比べる",
                   "合格予想と苦手な論点ランキング", "取得までの 24 の手順と期限の通知", "すべての問題に条文などの根拠"],
         price="基本は無料。全部使うなら買い切り ¥800（サブスク・広告なし）"),
    dict(key="karimapu", name="かりまぷ", sub="狩猟の地図・記録", icon="karimapu-icon.webp",
         status="live" if KARIMAP_LIVE else "soon", page="/map/" if KARIMAP_LIVE else None,
         platforms="iPhone・iPad" if KARIMAP_LIVE else "", img="karimap", go="appstore-map",
         shots=[("map", "ここで撃てる？"), ("record", "記録とメモ"), ("memo", "その場のメモ"), ("detail", "記録の詳細"),
                ("route", "ルート"), ("ledger", "実包の帳簿"), ("learn", "見方の講座"), ("plan", "無料と買い切り")],
         features=["いる場所が区域の中か外かを、画面の上に大きく", "銃猟できる時間の残りと、区域に近づいたときの知らせ",
                   "電池にやさしい記録と、押すだけのメモ", "GPX・KML のルートと、通る区域", "実包の帳簿を A4 で印刷・PDF",
                   "ハンターマップの見方の講座（6章18項目）", "地図を保存して、圏外の山でも"],
         price="安全に関わる機能はずっと無料。全部使うなら買い切り ¥800（サブスク・広告なし）"),
]
if not KARIMAP_LIVE:  # 準備中のあいだは名前とアイコンだけ
    APPS[-1].update(sub="かりべんの姉妹アプリ")
# 3 本目：本の管理と、テーマで読む読書（かりシリーズ）
APPS.append(dict(key="karimichi", name="かりみち", sub="本の管理と、テーマで読む読書", icon="karimichi-icon.webp",
                 status="soon", page=None, platforms="", shots=[], features=[], price=""))
if KARIMICHI_LIVE:
    APPS[-1].update(
        status="live", page="/michi/", platforms="iPhone・iPad", img="karimichi", go="appstore-michi",
        shots=[("photo", "撮って抜き書き"), ("map", "読書の地図"), ("shelf", "背表紙の本棚"), ("theme", "テーマで読む"),
               ("note", "ノートの文字起こし"), ("memo", "メモ"), ("stats", "読書の記録"), ("plan", "無料と買い切り")],
        features=["ページを撮って、残したい一節を指でなぞるだけ", "読んだ道のりが 1 枚の「読書の地図」に",
                  "問いに向けて、本を読む順に並べるテーマ", "背表紙が並ぶ本棚。バーコードで本を追加",
                  "読んだ冊数とページのグラフ", "ほかの読書記録の CSV を取り込み"],
        price="書斎・メモ・今年の記録はずっと無料。全部使うなら買い切り ¥800（サブスク・広告なし）")
STATUS = {"live": ("公開中", "live"), "soon": ("準備中", "soon")}


def go(c, key="appstore"):
    """ストアへの計測リンク。かりべん以外は置き場所の名前に _map / _michi を付けて分ける"""
    if key != "appstore":
        c += "_" + key.removeprefix("appstore-")
    return f"{GO}/go/{key}?s=site&amp;c={c}"


def phone(name, cls, alt):
    return (f'<div class="phone {cls}"><img src="/assets/img/hunting/{name}.webp" width="640" height="1391" '
            f'loading="eager" decoding="async" alt="{alt}"></div>')


def hero(a):
    """いちばん上の大きな特集パネル（公開中のアプリ）"""
    return f"""<article class="mk-hero">
<a class="mk-cover" href="{a['page']}" data-sheet="{a['key']}" aria-label="{a['name']}の詳細を見る"></a>
<div class="mk-copy">
<span class="mk-tag">NOW ON THE APP STORE</span>
<div class="mk-id"><img src="/assets/img/{a['icon']}" width="64" height="64" alt=""><div><h2>{a['name']}</h2><p>{a['sub']}</p></div></div>
<p class="mk-catch">狩猟免許、<br><em>取るまで迷わない。</em></p>
<ul class="mk-stats"><li><b>676<small>問</small></b><span>狩猟免許</span></li><li><b>759<small>問</small></b><span>猟銃講習</span></li><li><b>24<small>手順</small></b><span>取得ロードマップ</span></li></ul>
<div class="mk-actions"><a class="mk-get" href="{go('top_hero')}"><span class="mk-apple"></span>App Store で入手</a><a class="mk-more" href="{a['page']}">くわしく見る</a></div>
</div>
<div class="mk-art" aria-hidden="true">{phone("steps", "back", "")}{phone("home", "front", "")}
<img class="mk-float" src="/assets/img/{a['icon']}" width="96" height="96" alt=""></div>
</article>"""


def tile(a, i):
    label, cls = STATUS[a["status"]]
    if a["status"] == "live":
        cover = f'<a class="mk-cover" href="{a["page"]}" data-sheet="{a["key"]}" aria-label="{a["name"]}の詳細を見る"></a>'
        btn = f'<a class="mk-btn" href="{go("top_tile", a.get("go", "appstore"))}">入手</a>'
    else:
        cover = f'<a class="mk-cover" href="/kari/" aria-label="{a["name"]}（準備中）"></a>'
        btn = '<span class="mk-btn">準備中</span>'
    return f"""<article class="mk-tile {a['status']} rv" style="--d:{i * 80}ms">{cover}
<img src="/assets/img/{a['icon']}" width="76" height="76" alt="">
<div><b>{a['name']}</b><span class="sub">{a['sub']}</span>
<span class="mk-meta"><em class="pill {cls}">{label}</em>{f'<em class="pill">{a["platforms"]}</em>' if a["platforms"] else ""}</span></div>
{btn}</article>"""


def series_card():
    """かりシリーズへの入口（3 本のアイコンを並べる）"""
    icons = "".join(f'<img src="/assets/img/{a["icon"]}" width="64" height="64" alt="{a["name"]}">' for a in APPS)
    return f"""<section class="mk-next kari-band rv" id="next">
<svg class="mk-route" viewBox="0 0 420 200" aria-hidden="true"><path d="M10 180 C 80 170, 90 110, 160 118 S 250 60, 300 80 S 380 40, 410 20"/></svg>
<div class="kari-icons">{icons}</div>
<div><span class="k">KARI SERIES</span><h3>かりシリーズ</h3><p>山に入る前の勉強から、猟場の地図、読書まで。3 本でひとつながりに使えます。<a href="/kari/">かりシリーズを見る →</a></p></div>
</section>"""


def sheet(a):
    """詳細のシート（公開中のアプリだけ）"""
    shots = "".join(f'<figure><img src="/assets/img/{a.get("img", "hunting")}/{n}.webp" width="640" height="1391" loading="lazy" '
                    f'decoding="async" alt="{escape(t)}の画面"><figcaption>{escape(t)}</figcaption></figure>'
                    for n, t in a["shots"])
    feats = "".join(f"<li>{escape(f)}</li>" for f in a["features"])
    return f"""<dialog class="mk-sheet" id="sheet-{a['key']}" aria-label="{a['name']}">
<div class="sh-head"><img src="/assets/img/{a['icon']}" width="84" height="84" alt="">
<div class="sh-id"><span class="pill live">公開中</span><h3>{a['name']}</h3><p>{a['sub']}</p></div>
<a class="mk-get" href="{go('top_sheet', a.get('go', 'appstore'))}"><span class="mk-apple"></span>入手</a>
<button class="sh-close" type="button" aria-label="閉じる">✕</button></div>
<div class="sh-shots">{shots}</div>
<div class="sh-body"><h4>できること</h4><ul class="sh-feats">{feats}</ul>
<p class="sh-price">{escape(a['price'])}</p>
<p class="sh-links"><a class="btn" href="{a['page']}">くわしい紹介を見る</a><a href="/support/">サポート</a></p></div>
</dialog>"""


SCRIPT = """<script>
(function(){var d=document;d.documentElement.classList.add('js');
function open(k){var s=d.getElementById('sheet-'+k);if(!s||!s.showModal)return false;s.showModal();history.replaceState(null,'','#'+k);return true}
d.addEventListener('click',function(e){var a=e.target.closest('[data-sheet]');if(a&&!e.metaKey&&!e.ctrlKey&&open(a.dataset.sheet))e.preventDefault();
var c=e.target.closest('.sh-close');if(c)c.closest('dialog').close();
if(e.target.tagName==='DIALOG')e.target.close()});
d.querySelectorAll('dialog.mk-sheet').forEach(function(s){s.addEventListener('close',function(){history.replaceState(null,'',location.pathname)})});
var h=location.hash.slice(1);if(h)open(h);
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.12});
d.querySelectorAll('.rv').forEach(function(el){io.observe(el)})}else d.querySelectorAll('.rv').forEach(function(el){el.classList.add('in')})})();
</script>"""


def home(extra):
    """TOP の本文。extra = 約束・note・更新情報など、パネルの下に置く部分"""
    live = [a for a in APPS if a["status"] == "live"]
    return f"""<!--BAND-->
<div class="wrap mk-top">
<span class="eyebrow">KURUMI FACTORY · APPS</span>
<h1 class="mk-title">小さくて、<em>ちゃんと使える</em>アプリを。</h1>
<p class="lead">自分が毎日使いたいと思えるものだけを、ひとつずつ丁寧につくる個人の工房です。広告なし・登録なし・データは端末の中だけ。</p>
{hero(live[0])}
</div>
<!--/BAND-->
<div class="mk-sec-h"><h2>アプリ</h2><span>{len(APPS)} 本</span></div>
<div class="mk-grid">{"".join(tile(a, i) for i, a in enumerate(APPS))}</div>
{series_card()}
{extra}
{"".join(sheet(a) for a in live)}
{SCRIPT}"""

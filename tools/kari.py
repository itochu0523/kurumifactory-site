"""かりシリーズのページ（/kari/）。かりべん・かりまぷ・かりみちの 3 本を「取る・出る・深める」でつなげて紹介する親ページ。
アプリの台帳は market.APPS を使う（公開・準備中の切り替えもそちらに従う）。"""
from flags import KARIMICHI_LIVE
from market import APPS, tile

# 3 本のつながり。字＝大きく出す 1 文字、動詞、アプリ、ひとこと、できること
STEPS = [
    dict(char="取", verb="取る", app="kariben", catch="狩猟免許を、迷わず取る。",
         lead="試験の勉強から、猟銃の所持許可・狩猟者登録まで。取るまでの道のりを、ひとつのアプリで。",
         points=["狩猟免許 676 問・猟銃講習 759 問。すべての問題に条文などの根拠",
                 "試験日から逆算する学習プランと、合格予想・苦手な論点",
                 "取得までの 24 の手順と、期限の通知"]),
    dict(char="出", verb="出る", app="karimapu", catch="猟場で、迷わず判断する。",
         lead="山に出たら、いる場所と時間がいちばん大事。区域と時間を、ひと目で確かめられる地図。",
         points=["いる場所が区域の中か外かを、画面の上に大きく",
                 "銃猟できる時間の残りと、区域に近づいたときの知らせ",
                 "歩いた道・メモ・実包の帳簿。地図を保存して圏外の山でも"]),
    dict(char="深", verb="深める", app="karimichi", catch="本で、学びを深める。",
         lead="免許を取って山に出たら、次は知ることを深める番。読む順に並んだ本の道すじで、体系的に学ぶ。",
         points=["「狩猟免許の勉強で読む本」「狩猟を始めるときに読む本」「ロープワーク」のテーマ",
                 "読んだ本・読みたい本を、背表紙の本棚で管理",
                 "読んで感じたこと・心に残った一節をメモに"]),
]

# 3 本を続けて使うと、こうつながる（具体的な場面）
LINKS = [
    ("かりべんで覚えた", "鳥獣保護区・銃猟禁止区域のルール", "かりまぷで、猟場で確かめる"),
    ("かりまぷで歩いた", "山と獲物の記録", "かりみちで、本を読んで振り返る"),
    ("かりみちで読んだ", "猟法・獲物・山の知識", "次の猟期の判断に生かす"),
]


SOON = "" if KARIMICHI_LIVE else '<p class="muted">かりみちは準備中です。公開したら<a href="/news/">更新情報</a>と note でお知らせします。</p>\n'


def _app(key):
    return next(a for a in APPS if a["key"] == key)


def _step(i, s):
    a = _app(s["app"])
    status = '<em class="pill live">公開中</em>' if a["status"] == "live" else '<em class="pill soon">準備中</em>'
    more = f'<a class="kari-more" href="{a["page"]}">{a["name"]}をくわしく見る →</a>' if a.get("page") else ""
    pts = "".join(f"<li>{p}</li>" for p in s["points"])
    return f"""<section class="kari-card rv" style="--d:{i * 80}ms">
<div class="kari-char" aria-hidden="true">{s['char']}</div>
<div class="kari-body">
<div class="kari-id"><img src="/assets/img/{a['icon']}" width="56" height="56" alt=""><div><span class="kari-verb">{i + 1}. {s['verb']}</span><b>{a['name']}</b> {status}</div></div>
<h3>{s['catch']}</h3>
<p>{s['lead']}</p>
<ul>{pts}</ul>
{more}
</div>
</section>"""


def page():
    links = "".join(f'<li class="rv"><span class="k">{a}</span><b>{b}</b><span class="arrow">→ {c}</span></li>' for a, b, c in LINKS)
    icons = "".join(f'<img src="/assets/img/{a["icon"]}" width="88" height="88" alt="{a["name"]}">' for a in APPS)
    return ("かりシリーズ", "取る（かりべん）・出る（かりまぷ）・深める（かりみち）。狩猟免許の勉強から、猟場の地図、本で学びを深めるところまで、ひとつながりに使える Kurumi Factory の 3 本のアプリ。", f"""<!--BAND-->
<div class="wrap page-head kari-head"><span class="eyebrow">KARI SERIES</span>
<h1>取る、出る、<em>深める。</em></h1>
<p class="lead">狩猟に向き合う人のための 3 本のアプリ。免許を<b>取る</b>、猟場に<b>出る</b>、本で学びを<b>深める</b>。ひとつながりに使えるよう、同じ考え方でつくっています。</p>
<div class="kari-icons big">{icons}</div>
</div>
<!--/BAND-->
{"".join(_step(i, s) for i, s in enumerate(STEPS))}

<h2 class="section-title">3 本だと、こうつながる</h2>
<ol class="kari-links">{links}</ol>

<section class="kari-update rv">
<span class="k">SUPPORT</span>
<h2>買ったあとも、手厚くサポートします。</h2>
<p>買い切りでも、買って終わりにはしません。3 本とも、ずっと安心して使えるように支え続けます。</p>
<ul>
<li><b>法令・最新情報の変更に追従</b><span>狩猟の法令・告示・区域は毎年のように変わります。変更を追いかけて、問題・地図・本の情報をいつも最新に。</span></li>
<li><b>セキュリティはお任せください</b><span>預かるものを最小限にし、安全の仕組みを見直し続けます。</span></li>
<li><b>使いやすさを磨き続ける</b><span>いただいた声をもとに、画面と操作を改善し続けます。</span></li>
<li><b>機能アップで、ずっと使える</b><span>アップデートで機能を足し続け、長く使えるアプリに育てます。</span></li>
<li><b>お問い合わせにきちんとお返事</b><span>困ったときは<a href="/support/">サポート</a>へ。通常3営業日以内にお返事します。</span></li>
</ul>
</section>

<div class="mk-sec-h"><h2>アプリ</h2><span>{len(APPS)} 本</span></div>
<div class="mk-grid">{"".join(tile(a, i) for i, a in enumerate(APPS))}</div>

<h2 class="section-title">シリーズの約束</h2>
<div class="minis">
<div class="mini"><span class="ico">🔒</span><b>預かるものは最小限</b><p>3 本とも会員登録なしで、記録は端末の中だけに保存します。</p></div>
<div class="mini"><span class="ico">🚫</span><b>広告なし</b><p>画面に広告は出しません。</p></div>
<div class="mini"><span class="ico">🦌</span><b>同じ考え方でつくる</b><p>3 本とも同じ色と操作。ひとつ覚えれば、ほかもすぐ使えます。</p></div>
<div class="mini"><span class="ico">✉️</span><b>きちんとお返事</b><p>お問い合わせには、通常3営業日以内にお返事します。<a href="/support/">サポート</a></p></div>
</div>
{SOON}<script>
(function(){{var d=document;d.documentElement.classList.add('js');if(!('IntersectionObserver' in window)){{d.querySelectorAll('.rv').forEach(function(el){{el.classList.add('in')}});return}}
var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('in');io.unobserve(x.target)}}}})}},{{threshold:.12}});
d.querySelectorAll('.rv').forEach(function(el){{io.observe(el)}})}})();
</script>
""")

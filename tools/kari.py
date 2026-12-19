"""かりシリーズのページ（/kari/）。かりべん・かりまぷ・かりみちの 3 本をひとつながりで紹介する親ページ。
アプリの台帳は market.APPS を使う（公開・準備中の切り替えもそちらに従う）。"""
from flags import KARI_SET_PRICE
from market import APPS, tile

# 3 本のつながり（勉強 → 出猟 → 読み深める）
FLOW = [
    ("kariben-icon.webp", "かりべん", "取る", "狩猟免許・猟銃講習の勉強。試験日から逆算した学習プランと、取得までの 24 の手順。"),
    ("karimapu-icon.webp", "かりまぷ", "出る", "猟場で、いる場所が区域の中か外か、銃猟できる時間の残りをひと目で。歩いた道とメモの記録。"),
    ("karimichi-icon.webp", "かりみち", "深める", "読んだ本と、読みたい本の管理。「狩猟を体系的に学ぶ」など、テーマに沿って読む順に並べた本の道すじ。"),
]


def page():
    flow = "".join(f'''<li class="kari-step rv"><img src="/assets/img/{i}" width="72" height="72" alt="">
<div><span class="kari-verb">{v}</span><b>{n}</b><p>{t}</p></div></li>''' for i, n, v, t in FLOW)
    if KARI_SET_PRICE:
        set_html = f'''<p class="kari-price"><b>3 本セット {KARI_SET_PRICE}</b>（別々に買うと ¥2,400）</p>'''
    else:
        set_html = '''<p class="kari-price"><b>3 本セットを準備中です</b></p>
<p class="muted">3 本がそろったら、まとめてお得に使えるセットを用意します。内容と価格は、このページと<a href="/news/">更新情報</a>・note でお知らせします。いまは 1 本ずつ、基本は無料、全部使うなら買い切り ¥800 です。</p>'''
    return ("かりシリーズ", "狩猟免許の勉強「かりべん」、猟場の地図「かりまぷ」、本の管理と読書テーマ「かりみち」。山に入る前から猟場、読書まで、ひとつながりに使える Kurumi Factory のアプリ。", f"""<!--BAND-->
<div class="wrap page-head kari-head"><span class="eyebrow">KARI SERIES</span>
<h1>取る、出る、<em>深める。</em></h1>
<p class="lead">かりシリーズは、狩猟に向き合う人のための 3 本のアプリです。免許の勉強から、猟場の地図、読書で学びを深めるところまで、ひとつながりに使えます。</p>
<div class="kari-icons big">{"".join(f'<img src="/assets/img/{a["icon"]}" width="88" height="88" alt="{a["name"]}">' for a in APPS)}</div>
</div>
<!--/BAND-->
<h2 class="section-title">3 本のつながり</h2>
<ol class="kari-flow">{flow}</ol>

<div class="mk-sec-h"><h2>アプリ</h2><span>{len(APPS)} 本</span></div>
<div class="mk-grid">{"".join(tile(a, i) for i, a in enumerate(APPS))}</div>

<h2 class="section-title">3 本セット</h2>
<div class="kari-set">{set_html}</div>

<h2 class="section-title">シリーズの約束</h2>
<div class="minis">
<div class="mini"><span class="ico">🔒</span><b>預かるものは最小限</b><p>かりべん・かりまぷは登録なしで、記録は端末の中だけ。かりみちの同期は使いたい人だけ（Apple でサインイン）。</p></div>
<div class="mini"><span class="ico">🚫</span><b>広告・サブスクなし</b><p>有料の機能は買い切り。月額料金はありません。</p></div>
<div class="mini"><span class="ico">🦌</span><b>黄と墨でそろえる</b><p>3 本とも同じ色と操作の作り。ひとつ覚えれば、ほかもすぐ使えます。</p></div>
<div class="mini"><span class="ico">✉️</span><b>きちんとお返事</b><p>お問い合わせには、通常3営業日以内にお返事します。<a href="/support/">サポート</a></p></div>
</div>
<script>
(function(){{var d=document;if(!('IntersectionObserver' in window)){{d.querySelectorAll('.rv').forEach(function(el){{el.classList.add('in')}});return}}
var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('in');io.unobserve(x.target)}}}})}},{{threshold:.12}});
d.querySelectorAll('.rv').forEach(function(el){{io.observe(el)}})}})();
</script>
""")

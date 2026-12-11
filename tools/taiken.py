"""体験記（/hunting/taiken/）。content/taiken/*.md を記事ページと一覧パネルにし、note 用の文章も書き出す。

記事ファイルの形（先頭に --- で囲んだ設定、そのあと本文）:
    ---
    title: 狩猟を始めたきっかけ
    date: 2026-12-01
    icon: 🌲
    desc: 一覧と検索結果に出る 1〜2 文
    time: 20:00（任意。date と合わせた日本時間になるまでは「予告」だけ出す。予約公開は GitHub Actions が 1 時間ごとに作り直す）
    app: この話とつながるアプリの機能（1〜2 文。記事のあとのアプリ案内に出る）
    screen: steps（アプリ案内に出す画面。assets/img/hunting/<名前>.webp）
    tags: 狩猟免許体験日記, 狩猟免許, 初心者講習会（「, 」区切り。サイトのタグと note のハッシュタグになる）
    ---
    本文（## 見出し、- 箇条書き、**太字**、[文字](URL)、空行で段落）

使い方:
    python3 tools/build.py             … サイトに反映（build.py から呼ばれる）
    python3 tools/taiken.py --note     … note 用の文章を ../hunting-app/docs/note/taiken/ に書き出す
"""
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from html import escape
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "taiken"
SITE = "https://kurumifactory.com"
JST = timezone(timedelta(hours=9))
from lp import GO, shot, stores  # ストアへの計測リンクの置き場・画面・ストアボタン


def load():
    """記事を新しい順に読む。ファイル名（拡張子なし）が URL になる"""
    out = []
    for p in sorted(SRC.glob("*.md")) if SRC.exists() else []:
        text = p.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if not m:
            raise SystemExit(f"設定（--- で囲んだ部分）がありません: {p}")
        meta = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        for k in ("title", "date", "desc"):
            if not meta.get(k):
                raise SystemExit(f"{k} がありません: {p}")
        tags = [t.strip().lstrip("#") for t in re.split(r"[,、]", meta.get("tags", "")) if t.strip()]
        at = datetime.fromisoformat(f'{meta["date"]}T{meta.get("time", "00:00")}').replace(tzinfo=JST)
        out.append({**meta, "slug": p.stem, "body": m.group(2).strip(), "icon": meta.get("icon", "🌲"), "tags": tags, "at": at})
    return sorted(out, key=lambda a: a["at"], reverse=True)


def split(arts):
    """公開済み（新しい順）と、まだ公開時刻前の予告（近い順）に分ける"""
    # 確認用: TAIKEN_NOW=2026-12-08T20:00 で「その時刻のサイト」を作れる
    now = datetime.fromisoformat(os.environ["TAIKEN_NOW"]).replace(tzinfo=JST) if os.environ.get("TAIKEN_NOW") else datetime.now(JST)
    return [a for a in arts if a["at"] <= now], sorted((a for a in arts if a["at"] > now), key=lambda a: a["at"])


def when(a):
    """予告の表示（例: 12月8日（火）20時 公開予定）"""
    w = "月火水木金土日"[a["at"].weekday()]
    t = f'{a["at"].hour}時' + (f'{a["at"].minute}分' if a["at"].minute else "")
    return f'{a["at"].month}月{a["at"].day}日（{w}）{t} 公開予定'


def inline(s):
    s = escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\[(.+?)\]\((https?://[^)\s]+|/[^)\s]*)\)", r'<a href="\2">\1</a>', s)


def to_html(md):
    """必要なぶんだけの Markdown 変換（見出し・箇条書き・段落・引用・図）"""
    html, para, items = [], [], []

    def flush():
        if para:
            html.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
            para.clear()
        if items:
            html.append('<ul class="checks">' + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            items.clear()

    for line in md.splitlines():
        t = line.strip()
        if not t:
            flush()
        elif t.startswith("## "):
            flush(); html.append(f"<h2>{inline(t[3:])}</h2>")
        elif t.startswith("### "):
            flush(); html.append(f"<h3>{inline(t[4:])}</h3>")
        elif t.startswith(("- ", "・")):
            if para:
                flush()
            items.append(t[2:] if t.startswith("- ") else t[1:])
        elif m := re.fullmatch(r"!\[(.*?)\]\((/[^)\s]+)\)", t):
            # 本文の図（例: ![説明](/assets/img/taiken/xxx.webp)）
            flush(); html.append(f'<figure class="fig"><img src="{m[2]}" alt="{escape(m[1])}" loading="lazy" width="1280"></figure>')
        elif t.startswith("> "):
            flush(); html.append(f'<blockquote>{inline(t[2:])}</blockquote>')
        else:
            if items:
                flush()
            para.append(t)
    flush()
    return "\n".join(html)


def ymd(d):
    y, m, dd = d.split("-")
    return f"{y}年{int(m)}月{int(dd)}日"


def tag_path(t):
    """ページの置き場（フォルダ名は日本語のまま）"""
    return f"/hunting/taiken/tag/{t}/"


def tag_url(t):
    """リンク用（% 表記）"""
    return quote(tag_path(t))


def chips(tags):
    """タグの一覧（押すとそのタグの記事だけの一覧へ）"""
    return ('<div class="chips tk-chips">' + "".join(f'<a class="chip small" href="{tag_url(t)}">#{escape(t)}</a>' for t in tags)
            + "</div>") if tags else ""


COVER = "/assets/img/taiken/cover/{}.webp"  # 一覧の表紙（note の見出し画像を縮小したもの。無ければ文字の表紙）


def col_no(a):
    """タイトルの【コラムN】から番号を取る（無ければ None）"""
    m = re.search(r"【コラム(\d+)】", a["title"])
    return int(m[1]) if m else None


def short_title(a):
    """表示用のタイトル（【コラムN】は番号の札に出すので外す）"""
    return re.sub(r"^【コラム\d+】\s*", "", a["title"])


def cover(a, eager=False):
    """表紙。画像があれば画像、無ければ番号とアイコンの文字表紙"""
    if (ROOT / COVER.format(a["slug"]).lstrip("/")).exists():
        return (f'<span class="tk-cover"><img src="{COVER.format(a["slug"])}" alt="" width="960" height="503"'
                f'{"" if eager else " loading=\"lazy\""} decoding="async"></span>')
    n = col_no(a)
    return (f'<span class="tk-cover tk-cover-text"><span class="tk-cover-icon">{a["icon"]}</span>'
            f'<span class="tk-cover-no">{f"COLUMN {n:02d}" if n else "体験日記"}</span></span>')


def thumb(a):
    """前後の話ボタンの小さい表紙"""
    if (ROOT / COVER.format(a["slug"]).lstrip("/")).exists():
        return f'<img class="tk-thumb" src="{COVER.format(a["slug"])}" alt="" width="160" height="84" loading="lazy" decoding="async">'
    return f'<span class="tk-thumb tk-thumb-text">{a["icon"]}</span>'


def badge_no(a):
    n = col_no(a)
    return f'<span class="tk-no">コラム{n}</span>' if n else ""


def card(a, feature=False):
    """一覧のカード。feature=True は一番新しい話（PC では横長の大きいカード）"""
    tags = [t for t in a["tags"] if t != "狩猟免許体験日記"][:3]
    return (f'<a class="tk-card{" tk-feature" if feature else ""}" href="/hunting/taiken/{a["slug"]}/">{cover(a, feature)}'
            f'<span class="tk-body"><span class="tk-meta">{badge_no(a)}'
            f'{"<span class=tk-new>NEW</span>" if feature else ""}<time datetime="{a["date"]}">{ymd(a["date"])}</time></span>'
            f'<b class="tk-title">{escape(short_title(a))}</b>'
            f'<span class="tk-desc">{escape(a["desc"])}</span>'
            f'<span class="tk-tags">{"".join(f"<span>#{escape(t)}</span>" for t in tags)}</span>'
            f'<span class="tk-more">読む <span aria-hidden="true">→</span></span></span></a>')


def teaser_card(a):
    """予告（リンクなし。本文はまだ出さない）。細い帯で出す"""
    return (f'<div class="tk-teaser"><span class="tk-teaser-label">次回予告</span>'
            f'<span class="tk-teaser-body">{badge_no(a)}<b>{escape(short_title(a))}</b></span>'
            f'<span class="tk-teaser-when">{when(a)}</span></div>')


def grid(arts, soon=(), feature=True):
    """予告の帯＋カードの並び。feature=True なら先頭を大きく"""
    cards = "".join(card(a, feature and i == 0) for i, a in enumerate(arts))
    return f'{"".join(teaser_card(a) for a in soon)}<div class="tk-grid">{cards}</div>'


def toc(seq, soon, cur):
    """シリーズのもくじ（書いた順）。今読んでいる話に印、予告は日時だけ"""
    li = "".join(
        f'<li{" class=cur" if a is cur else ""}><span class="no">{i + 1}</span>'
        + (f'<span><b>{escape(short_title(a))}</b><span class="tk-here">いま読んでいる話</span></span>' if a is cur
           else f'<a href="/hunting/taiken/{a["slug"]}/">{escape(short_title(a))}</a>')
        + "</li>" for i, a in enumerate(seq))
    li += "".join(f'<li class="soon"><span class="no">{len(seq) + j + 1}</span><span>{escape(short_title(a))}'
                  f'<span class="muted small">　{when(a)}</span></span></li>' for j, a in enumerate(soon))
    return f'<nav class="panel toc tk-toc" aria-label="もくじ"><span class="tk-toc-head"><span class="tk-toc-kicker">SERIES</span><b>狩猟免許体験日記 もくじ</b></span><ol>{li}</ol></nav>'


def app_box(a):
    """記事のすぐ下のアプリ案内。この話とつながる機能を書き、ストアへは記事ごとに数える"""
    text = a.get("app") or "狩猟免許と猟銃講習の勉強は、アプリ「かりべん」で。"
    c = f"taiken_{a['slug']}"
    return f"""<div class="cta cta-band band app-box">
<div class="cta-body">
<span class="eyebrow"><img src="/assets/img/kariben-icon.webp" width="44" height="44" alt="">この話とつながる「かりべん」の機能</span>
<p>{inline(text)}</p>
<p class="small muted">まずは無料で。全部使うなら買い切り ¥800（月額料金・広告なし）。</p>
{stores(c)}
<p><a class="btn" href="/hunting/?from={c}">アプリのくわしい紹介を見る</a></p>
</div>
{shot(a.get("screen", "home"), "かりべんの画面")}
</div>"""


def latest_block(n=3):
    """トップ・アプリ紹介ページに置く入口（次回予告と新しい話）。記事がなければ空"""
    arts, soon = split(load())
    if not arts:
        return ""
    return (f'<h2 class="section-title">📔 狩猟免許体験日記</h2>'
            f'<p class="muted">狩猟免許と猟銃の所持許可を、実際に取るまでの記録。つまずいたこと、反省したことを、そのまま書いています。</p>'
            f'{grid(arts[:n], soon[:1])}'
            f'<p><a href="/hunting/taiken/">すべての話を読む →</a></p>')


def pages(cta):
    """記事がひとつも無いときは何も作らない（空の一覧を公開しない）"""
    arts, soon = split(load())
    if not arts:
        return {}
    out = {}
    # タグは記事数の多い順（同数なら最初に出てきた順）
    all_tags = sorted(dict.fromkeys(t for a in arts for t in a["tags"]),
                      key=lambda t: -sum(t in a["tags"] for a in arts))
    out["/hunting/taiken/"] = ("狩猟免許体験日記", "狩猟免許の取得から猟銃の所持許可まで。現場でしかわからないことを、体験から書いています。", f"""
<span class="badge">📔 体験日記</span>
<h1>狩猟免許体験日記</h1>
<p class="lead">狩猟免許の取得から、猟銃の所持許可まで。<br>困ったこと、助けてもらったこと、現場でしかわからないことを書いています。</p>
{chips(all_tags)}
{grid(arts, soon)}
{cta}
""")
    for t in all_tags:
        xs = [a for a in arts if t in a["tags"]]
        out[tag_path(t)] = (f"#{t}｜狩猟免許体験日記", f"狩猟免許体験日記のうち、「{t}」の記事の一覧です。", f"""
<p class="muted small"><a href="/hunting/taiken/">狩猟免許体験日記</a> › タグ</p>
<span class="badge">🏷 タグ</span>
<h1>#{escape(t)}</h1>
<p class="lead">「{escape(t)}」の記事 {len(xs)} 本</p>
{grid(xs)}
{chips(all_tags)}
{cta}
""")
    # 一覧は新しい順、記事どうしのページ送りは書いた順（古い→新しい）
    seq = list(reversed(arts))
    for i, a in enumerate(seq):
        prev, nxt = (seq[i - 1] if i > 0 else None), (seq[i + 1] if i + 1 < len(seq) else None)
        def btn(x, cls, label):
            if not x and cls == "next" and soon:  # 最新話の「次の話」は予告にする
                x = soon[0]
                return (f'<span class="pg tk-pg next soon"><span class="tk-pg-text"><small>次回予告 · {when(x)}</small>'
                        f'<b>{escape(short_title(x))}</b></span>{thumb(x)}</span>')
            if not x:
                return '<span class="pg empty"></span>'
            body = f'<span class="tk-pg-text"><small>{label}</small><b>{escape(short_title(x))}</b></span>'
            return (f'<a class="pg tk-pg {cls}" href="/hunting/taiken/{x["slug"]}/" data-{cls}>'
                    + (thumb(x) + body if cls == "prev" else body + thumb(x)) + '</a>')
        n = col_no(a)
        mins = max(1, round(len(re.sub(r"\s", "", a["body"])) / 500))  # 1 分 500 字で読む目安
        out[f"/hunting/taiken/{a['slug']}/"] = (a["title"], a["desc"], f"""
<nav class="tk-crumb small" aria-label="現在地"><a href="/hunting/taiken/">狩猟免許体験日記</a><span aria-hidden="true">›</span><span>{f"コラム{n}" if n else escape(short_title(a))}</span></nav>
<header class="tk-hero">
{cover(a, eager=True)}
<div class="tk-hero-body">
<div class="tk-meta">{badge_no(a)}<time datetime="{a["date"]}">{ymd(a["date"])}</time><span>約{mins}分で読めます</span><span>全{len(seq)}話中 第{i + 1}話</span></div>
<h1 class="tk-h1">{escape(short_title(a))}</h1>
<p class="tk-lead">{escape(a["desc"])}</p>
{chips(a["tags"])}
</div>
</header>
<article class="tk-article">
{to_html(a["body"])}
</article>
{app_box(a)}
<div class="pager tk-pager">{btn(prev, "prev", "← 前の話")}{btn(nxt, "next", "次の話 →")}</div>
{toc(seq, soon, a)}
<p class="tk-back"><a class="btn" href="/hunting/taiken/">狩猟免許体験日記の一覧へ</a></p>
""")
    return out


def note_drafts():
    """note に貼る文章。サイトの記事へ戻るリンクには、どの記事から来たかを付ける"""
    out_dir = ROOT.parent / "hunting-app" / "docs" / "note" / "taiken"
    out_dir.mkdir(parents=True, exist_ok=True)
    for a in load():
        u = lambda path: f"{SITE}{path}?utm_source=note&utm_medium=article&utm_campaign=taiken-{a['slug']}"
        body = re.sub(r"^- ", "・", a["body"], flags=re.M)
        text = "\n".join([
            f"# {a['title']}", "",
            "ハッシュタグ: " + " ".join("#" + t for t in a["tags"]), "", "---", "",
            body, "", "---", "",
            "「狩猟免許体験日記」は、サイトにもまとめています。",
            f"👉 狩猟免許体験日記（一覧）: {u('/hunting/taiken/')}", "",
            "狩猟免許と猟銃講習の勉強には、アプリ「かりべん」を作りました。",
            "狩猟免許 676問・猟銃講習 759問、鳥獣図鑑、まぎらわしい数字のまとめ、合格予想の分析、取得までの手続きと期限の通知まで。",
            "まずは無料で。全部使うなら買い切り ¥800（月額料金・広告なし）。",
            f"👉 アプリの紹介: {u('/hunting/')}",
            f"👉 App Store: {GO}/go/appstore?s=note&m=article&c=taiken_{a['slug']}", "Android 版は準備中です。", ""])
        p = out_dir / f"{a['slug']}.md"
        p.write_text(text, encoding="utf-8")
        print("note 用", p)


if __name__ == "__main__" and "--note" in sys.argv:
    note_drafts()

"""AKK renderer: content dict + style -> 1080x1350 PNG slides.

Every post gets its own palette + background style + layout (see pick_style in run.py),
so the page never looks like one repeated template.
"""
import base64
import html
import mimetypes
import os
import pathlib

import icons

W, H = 1080, 1350

# name: (bg, bg2, fg, muted, accent, accent2, card)
PALETTES = {
    "graphite_blue":   ("#0d0f14", "#1a2030", "#ffffff", "#9aa4b8", "#2f7bff", "#ff3b4e", "#151a26"),
    "cream_green":     ("#f6f1e4", "#e9e2cc", "#16301f", "#5d6b5a", "#1f9d55", "#ff8a1f", "#fffaf0"),
    "navy_orange":     ("#0a1a33", "#132a4f", "#ffffff", "#9fb3d1", "#ff7a1a", "#38d6c4", "#10233f"),
    "purple_silver":   ("#1c1133", "#2d1b52", "#f4f1ff", "#b9b0d6", "#b388ff", "#e6e6f0", "#24173f"),
    "black_gold":      ("#0b0b0b", "#1b1710", "#ffffff", "#b3a98f", "#e8b923", "#ffffff", "#15130e"),
    "white_blue":      ("#f7fafc", "#e3edf7", "#0f2a43", "#5b7186", "#1b6ef3", "#22b573", "#ffffff"),
    "midnight_violet": ("#0b1026", "#1f1747", "#ffffff", "#a7a9d6", "#7c6cff", "#4dd2ff", "#141a3a"),
    "charcoal_neon":   ("#050505", "#101810", "#ffffff", "#b5b5b5", "#39ff14", "#ffffff", "#0e0e0e"),
    "sand_red":        ("#efe6d8", "#e0d2bc", "#2a1d17", "#74645a", "#d6372b", "#2a1d17", "#faf4ea"),
    "forest_lime":     ("#0e2118", "#16402b", "#f3fff0", "#a6c4b2", "#b6f23b", "#ffd166", "#12301f"),
}
BG_STYLES = ["glow", "grid", "diagonal", "solid", "rings"]
MOTIVATION_LAYOUTS = ["left_bold", "center_frame", "split_line", "bands"]
GUIDE_LAYOUTS = ["checklist", "myth_fact", "big_numbers"]

FONT_STACK = "'Anton','Bebas Neue','Impact','Arial Narrow',sans-serif"
BODY_STACK = "'Poppins','Montserrat','Segoe UI','Helvetica Neue','Liberation Sans',Arial,sans-serif"

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{background:var(--bg);color:var(--fg);font-family:__BODY__;position:relative}
.bgfx{position:absolute;inset:0;z-index:0}
.wrap{position:absolute;inset:0;z-index:2}
.h{font-family:__HEAD__;text-transform:uppercase;letter-spacing:1px;line-height:1.02}
.foot{position:absolute;left:0;right:0;bottom:0;height:150px;display:flex;align-items:center;
 justify-content:space-between;padding:0 60px;background:color-mix(in srgb,var(--bg) 82%,#000);z-index:6;
 border-top:4px solid var(--accent)}
.fl{display:flex;align-items:center;gap:20px}
.logo{width:84px;height:84px;border-radius:20px;background:var(--accent);color:var(--bg);font-family:__HEAD__;
 font-size:50px;display:flex;align-items:center;justify-content:center;letter-spacing:1px;
 box-shadow:0 0 0 4px color-mix(in srgb,var(--fg) 25%,transparent)}
.logo.s{width:54px;height:54px;border-radius:14px;font-size:32px;box-shadow:none}
.brand{font-family:__HEAD__;font-size:36px;letter-spacing:4px;color:var(--fg);line-height:1.1}
.brand b{color:var(--accent);font-weight:400}
.hnd{font-size:24px;font-weight:700;color:var(--muted);letter-spacing:.5px;margin-top:2px}
.cta{background:var(--accent);color:var(--bg);font-weight:800;font-size:34px;padding:18px 34px;border-radius:70px;
 letter-spacing:1px;box-shadow:0 6px 0 color-mix(in srgb,var(--accent) 55%,#000)}
.disc{position:absolute;left:80px;right:80px;bottom:166px;font-size:20px;color:var(--muted);line-height:1.35}
.wm{position:absolute;top:28px;right:44px;z-index:7;display:flex;align-items:center;gap:12px;font-size:25px;
 font-weight:800;letter-spacing:.5px;color:var(--fg);opacity:.85;background:color-mix(in srgb,var(--bg) 70%,transparent);
 padding:6px 16px 6px 8px;border-radius:40px}
.diag{position:absolute;inset:0;z-index:0;overflow:hidden;pointer-events:none}
.diag div{position:absolute;left:-200px;right:-200px;top:520px;transform:rotate(-28deg);text-align:center;
 font-family:__HEAD__;font-size:130px;letter-spacing:14px;color:var(--fg);opacity:.06;white-space:nowrap}
.ic{display:flex;align-items:center;justify-content:center;flex:0 0 96px;width:96px;height:96px;border-radius:50%;
 background:color-mix(in srgb,var(--fg) 10%,var(--card));overflow:hidden}
.ic svg{width:70px;height:70px}.ic img{width:100%;height:100%;object-fit:cover}
.pill{display:inline-block;border:3px solid var(--accent);color:var(--accent);padding:10px 26px;
 border-radius:60px;font-weight:700;font-size:28px}
"""


def _css(pal_name, bg_style):
    bg, bg2, fg, muted, acc, acc2, card = PALETTES[pal_name]
    root = (":root{--bg:%s;--bg2:%s;--fg:%s;--muted:%s;--accent:%s;--accent2:%s;--card:%s}"
            % (bg, bg2, fg, muted, acc, acc2, card))
    css = BASE_CSS.replace("__HEAD__", FONT_STACK).replace("__BODY__", BODY_STACK)
    fx = {
        "glow": ".bgfx{background:radial-gradient(circle at 85% 8%,color-mix(in srgb,var(--accent) 35%,transparent),transparent 55%),var(--bg)}",
        "grid": ".bgfx{background-image:linear-gradient(color-mix(in srgb,var(--fg) 7%,transparent) 2px,transparent 2px),linear-gradient(90deg,color-mix(in srgb,var(--fg) 7%,transparent) 2px,transparent 2px);background-size:70px 70px;background-color:var(--bg)}",
        "diagonal": ".bgfx{background:linear-gradient(135deg,var(--bg) 0 58%,var(--bg2) 58% 100%)}",
        "solid": ".bgfx{background:var(--bg)}",
        "rings": ".bgfx{background:radial-gradient(circle at 100% 100%,transparent 0 260px,color-mix(in srgb,var(--accent) 22%,transparent) 262px 270px,transparent 272px 400px,color-mix(in srgb,var(--accent) 14%,transparent) 402px 408px,transparent 410px),var(--bg)}",
    }[bg_style]
    return root + css + fx


def e(x):
    return html.escape(str(x))


HANDLE = os.environ.get("AKK_HANDLE", "@abulkalamkinetix")
CTAS = ["SAVE KARO", "SHARE KARO", "FOLLOW KARO"]


def _footer(page=None, total=None, cta=None):
    """Every image carries: AK logo badge, brand + handle, big filled CTA, top-right handle chip, faint diagonal watermark."""
    cta = cta or CTAS[((page or 1) - 1) % len(CTAS)]
    pg = f" &nbsp;{page}/{total}" if page else ""
    return (f'<div class="diag"><div>ABUL KALAM KINETIX</div></div>'
            f'<div class="wm"><span class="logo s">AK</span>{e(HANDLE)}{pg}</div>'
            f'<div class="foot"><div class="fl"><div class="logo">AK</div><div><div class="brand">ABUL KALAM <b>KINETIX</b></div>'
            f'<div class="hnd">{e(HANDLE)}</div></div></div>'
            f'<div class="cta">{e(cta)} &#10003;</div></div>')


def _data_uri(path):
    p = pathlib.Path(path)
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


NUMB = '<div class="num">{}</div>'


def _ic(item, images, n):
    """Round item badge: real photo if fetched, else vector icon, else nothing."""
    ph = (images or {}).get(f"item{n}")
    if ph and pathlib.Path(ph).exists():
        return f'<div class="ic"><img src="{_data_uri(ph)}"></div>'
    sv = icons.svg(item.get("icon", ""))
    return f'<div class="ic">{sv}</div>' if sv else ""


def _page(body, style, page=None, total=None, extra_css="", cta=None):
    css = _css(style["palette"], style["bg"]) + extra_css
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div class="bgfx"></div>{_footer(page, total, cta)}<div class="wrap">{body}</div></body></html>')


# ---------------------------------------------------------------- motivation
def motivation(p, style, images=None):
    raw = p["lines"]
    lines = [e(l) for l in raw]
    tag = e(p.get("tag", "DISCIPLINE"))
    sub = e(p.get("sub", ""))
    lay = style["layout"]
    punch = lines[-1]
    rest = lines[:-1]
    n = sum(len(x) for x in raw)  # auto-fit: more text -> smaller type, so nothing ever overlaps
    S = 104 if n <= 45 else 88 if n <= 65 else 74 if n <= 85 else 62
    P = round(S * 1.1)
    css = """
.tag{position:absolute;left:80px;top:90px;font-size:30px;letter-spacing:9px;font-weight:700;color:var(--accent)}
.bar{position:absolute;left:80px;top:150px;width:120px;height:8px;background:var(--accent)}
.q{position:absolute;left:70px;top:170px;font-family:Georgia,serif;font-size:220px;line-height:1;color:var(--accent);opacity:.9}
.txt{position:absolute;left:80px;right:80px;top:400px;bottom:190px;display:flex;flex-direction:column;justify-content:center}
.l{font-family:__HEAD__;text-transform:uppercase;font-size:__S__px;line-height:1.1;margin-bottom:14px}
.l.p{color:var(--accent);font-size:__P__px;margin-top:22px}
.sub{margin-top:36px;font-size:32px;line-height:1.45;color:var(--muted);font-weight:500}
""".replace("__HEAD__", FONT_STACK).replace("__S__", str(S)).replace("__P__", str(P))
    if lay == "center_frame":
        css += ".tag,.bar,.q{display:none}.txt{top:150px;text-align:center}.frame{position:absolute;inset:90px 50px 150px 50px;border:4px solid var(--accent);opacity:.55}.txt{left:120px;right:120px}"
    elif lay == "split_line":
        css += ".q{display:none}.in{border-left:12px solid var(--accent);padding-left:46px}"
    elif lay == "bands":
        css += ".q{display:none}.l{background:var(--card);border-left:14px solid var(--accent);padding:18px 28px;font-size:%dpx}.l.p{background:var(--accent);color:var(--bg);border-left-color:var(--fg);font-size:%dpx;margin-top:0}" % (round(S * .85), round(P * .85))
    photo = (images or {}).get("photo")
    art = icons.svg(p.get("art", ""))
    if photo and pathlib.Path(photo).exists():
        css += (".hero{position:absolute;inset:0;background:url(%s) center/cover;z-index:0}"
                ".hero:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.72) 55%%,rgba(0,0,0,.9))}"
                ".l,.sub{color:#fff!important;text-shadow:0 3px 14px rgba(0,0,0,.7)}.l.p{color:var(--accent)!important}.bands .l{background:rgba(0,0,0,.45)}" % _data_uri(photo))
        art = ""
    if art:
        css += ".art{position:absolute;right:60px;top:70px;width:300px;height:300px;opacity:.95;filter:drop-shadow(0 8px 0 rgba(0,0,0,.25))}.art svg{width:100%;height:100%}"
    body = '<div class="hero"></div>' if (photo and pathlib.Path(photo).exists()) else ""
    body += f'<div class="art">{art}</div>' if art else ""
    body += '<div class="frame"></div>' if lay == "center_frame" else ""
    body += f'<div class="tag">{tag}</div><div class="bar"></div><div class="q">&ldquo;</div>'
    body += '<div class="txt"><div class="in">' + "".join(f'<div class="l">{l}</div>' for l in rest) + f'<div class="l p">{punch}</div>'
    body += (f'<div class="sub">{sub}</div>' if sub else "") + "</div></div>"
    return _page(body, style, extra_css=css, cta=p.get("cta"))



# ---------------------------------------------------------------- legend quote (silhouette icon + verified quote)
LEGEND_CSS = """
.fig{position:absolute;left:50%;top:70px;width:520px;height:600px;margin-left:-260px;color:var(--accent)}
.fig svg{width:100%;height:100%;filter:drop-shadow(0 10px 0 rgba(0,0,0,.35))}
.glow{position:absolute;left:50%;top:150px;width:700px;height:700px;margin-left:-350px;border-radius:50%;
 background:radial-gradient(circle,color-mix(in srgb,var(--accent) 38%,transparent),transparent 65%)}
.nm{position:absolute;left:0;right:0;top:640px;text-align:center}
.nm .n{display:inline-block;background:var(--accent);color:var(--bg);font-family:__HEAD__;font-size:62px;letter-spacing:4px;
 padding:6px 32px;text-transform:uppercase}
.nm .r{margin-top:10px;font-size:26px;letter-spacing:8px;font-weight:700;color:var(--muted);text-transform:uppercase}
.qt{position:absolute;left:80px;right:80px;top:780px;bottom:180px;display:flex;flex-direction:column;justify-content:center;text-align:center}
.qt .q{font-family:__HEAD__;text-transform:uppercase;line-height:1.12;font-size:__QS__px}
.qt .q:before{content:"\\201C";color:var(--accent)}.qt .q:after{content:"\\201D";color:var(--accent)}
.qt .m{margin-top:22px;font-size:30px;font-weight:700;color:var(--accent);line-height:1.35}
.qt .strip{margin-top:26px;align-self:center;border:3px solid var(--accent);color:var(--accent);font-weight:800;font-size:26px;letter-spacing:2px;padding:10px 26px;border-radius:50px}
"""


def legend(p, style, images=None):
    lg = p["legend"]
    q = p["quote"]
    qs = 62 if len(q) <= 60 else 52 if len(q) <= 95 else 44
    css = LEGEND_CSS.replace("__HEAD__", FONT_STACK).replace("__QS__", str(qs))
    ph = (images or {}).get("legend")
    if ph and pathlib.Path(ph).exists():  # user-supplied photo (own rights): full-bleed with dark gradient
        css += (".phot{position:absolute;left:0;right:0;top:0;height:800px;background:url(%s) center top/cover}"
                ".phot:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 40%%,var(--bg) 100%%)}" % _data_uri(ph))
        fig = '<div class="phot"></div>'
    else:
        fig = f'<div class="glow"></div><div class="fig">{icons.figure(lg.get("pose", "boxer"))}</div>'
    body = (fig +
            f''
            f'<div class="nm"><div class="n">{e(lg["name"])}</div><div class="r">{e(lg.get("role", ""))}</div></div>'
            f'<div class="qt"><div class="q">{e(q)}</div>'
            + (f'<div class="m">{e(p["match"])}</div>' if p.get("match") else "")
            + '<div class="strip">SAVE KARO &nbsp;&bull;&nbsp; DOST KO BHEJO &nbsp;&bull;&nbsp; FOLLOW KARO</div></div>')
    return _page(body, style, extra_css=css, cta=p.get("cta"))

# ---------------------------------------------------------------- practical guide
DISCLAIMER = "General jaankari hai, medical advice nahi. Chot ya bimari ho to doctor se poochein."


def guide(p, style, images=None):
    lay = style["layout"]
    title = e(p["title"])
    hook = e(p.get("hook", ""))
    take = e(p.get("takeaway", ""))
    css = """
.title{position:absolute;left:80px;right:80px;top:80px;font-size:96px}
.hook{position:absolute;left:80px;right:80px;top:300px;font-size:32px;color:var(--muted);font-weight:500;line-height:1.4}
.list{position:absolute;left:80px;right:80px;top:390px}
.take{position:absolute;left:80px;right:80px;bottom:228px;background:var(--accent);color:var(--bg);
 padding:24px 34px;font-size:34px;font-weight:700;line-height:1.35;border-radius:18px}
.row{display:flex;gap:26px;align-items:flex-start;margin-bottom:26px}
.num{flex:0 0 74px;height:74px;border-radius:50%;background:var(--accent);color:var(--bg);font-family:__HEAD__;font-size:44px;display:flex;align-items:center;justify-content:center}
.rh{font-size:38px;font-weight:700;line-height:1.2}
.rd{font-size:28px;color:var(--muted);line-height:1.35;margin-top:4px;font-weight:500}
.card{background:var(--card);border-radius:18px;padding:22px 28px;margin-bottom:22px}
.myth{font-size:28px;color:var(--muted);text-decoration:line-through;font-weight:600}
.fact{font-size:34px;font-weight:700;margin-top:8px;line-height:1.3}
.fact b{color:var(--accent)}
.big{font-family:__HEAD__;font-size:92px;color:var(--accent);flex:0 0 250px;line-height:1}
.card.row{align-items:center}
""".replace("__HEAD__", FONT_STACK)
    items = p.get("items", [])
    dense = len(items) >= 5 or sum(len(i.get("d", "")) for i in items) > 260
    if dense and lay == "big_numbers":
        css += (".big{font-size:58px;flex:0 0 170px}.ic{flex:0 0 84px;width:84px;height:84px}.ic svg{width:60px;height:60px}.card{padding:10px 22px;margin-bottom:12px;gap:18px;align-items:center}"
                ".card .rd{font-size:27px!important}.take{bottom:228px}")
    if lay == "myth_fact":
        rows = "".join(
            f'<div class="card" style="display:flex;gap:22px;align-items:center">{_ic(i, images, n)}<div><div class="myth">MYTH: {e(i["myth"])}</div><div class="fact"><b>FACT:</b> {e(i["fact"])}</div></div></div>'
            for n, i in enumerate(items[:4], 1))
    elif lay == "big_numbers":
        rows = "".join(
            f'<div class="card row">{_ic(i, images, n)}<div class="big">{e(i["h"])}</div><div><div class="rd" style="color:var(--fg);font-size:32px;font-weight:600;line-height:1.3">{e(i["d"])}</div></div></div>'
            for n, i in enumerate(items[:5], 1))
    else:
        rows = "".join(
            f'<div class="row">{_ic(i, images, n) or NUMB.format(n)}<div><div class="rh">{e(i["h"])}</div><div class="rd">{e(i["d"])}</div></div></div>'
            for n, i in enumerate(items[:5], 1))
    body = f'<div class="title h">{title}</div><div class="hook">{hook}</div><div class="list">{rows}</div>'
    if take:
        body += f'<div class="take">{take}</div>'
    body += f'<div class="disc">{DISCLAIMER}</div>'
    return _page(body, style, extra_css=css)


# ---------------------------------------------------------------- 3D exercise carousel
def _img_block(path, label):
    if path and pathlib.Path(path).exists():
        return f'<div class="imgbox"><img src="{_data_uri(path)}"></div>'
    low = str(label).lower()
    if any(k in low for k in ("squat", "lunge", "deadlift", "leg", "calf")):
        pose = "sprinter"
    elif any(k in low for k in ("row", "pull", "pulldown", "lat")):
        pose = "boxer"
    else:
        pose = "bodybuilder"
    # Stylised, original SVG silhouette fallback: no stock-image dependency or paid credits.
    figure = icons.figure(pose, color="var(--accent)")
    return (
        '<div class="imgbox vector">'
        + figure
        + f'<div class="vector-label">{e(str(label).upper())} • ILLUSTRATIVE FORM</div>'
        + '</div>'
    )


EX_CSS = """
.top{position:absolute;left:80px;right:80px;top:60px}
.kick{font-size:26px;letter-spacing:7px;font-weight:700;color:var(--accent)}
.name{font-size:84px;margin-top:8px}
.imgbox{position:absolute;left:80px;right:80px;top:300px;height:480px;border-radius:22px;overflow:hidden;background:var(--card);display:flex;align-items:center;justify-content:center}
.imgbox img{width:100%;height:100%;object-fit:contain}
.imgbox.vector{flex-direction:column;gap:8px;padding:10px 0;background:linear-gradient(145deg,var(--card),var(--bg2))}
.imgbox.vector svg{height:82%;width:auto;max-width:75%;filter:drop-shadow(0 14px 14px rgba(0,0,0,.28))}
.vector-label{font-size:18px;letter-spacing:2px;font-weight:800;color:var(--muted);text-align:center}
.imgbox.ph{color:var(--muted);font-size:30px;border:3px dashed var(--muted)}
.stat{position:absolute;left:80px;right:80px;top:800px;text-align:center}
.stat .pill{font-size:34px;color:var(--fg);border-color:var(--fg)}
.stat .pill i{color:var(--accent);font-style:normal;padding:0 12px}
.mus{position:absolute;left:80px;right:80px;top:880px;font-size:27px;color:var(--muted);text-align:center;font-weight:600}
.cols{position:absolute;left:80px;right:80px;top:940px;display:flex;gap:24px}
.col{flex:1;background:var(--card);border-radius:18px;padding:20px 24px;min-height:200px}
.col h3{font-size:30px;letter-spacing:3px;margin-bottom:8px}
.good h3{color:var(--accent)}.bad h3{color:#ff4d4d}
.col li{list-style:none;font-size:27px;line-height:1.25;margin-top:6px;font-weight:600}
.good li:before{content:"\\2713  ";color:var(--accent);font-weight:800}
.bad li:before{content:"\\2717  ";color:#ff4d4d;font-weight:800}
"""


def exercise_slide(ex, idx, total_ex, style, page, total_pages, img_path=None):
    good = "".join(f"<li>{e(t)}</li>" for t in ex["good"][:3])
    bad = "".join(f"<li>{e(t)}</li>" for t in ex["bad"][:3])
    prim = e(", ".join(ex.get("primary", [])))
    sec = e(", ".join(ex.get("secondary", [])))
    body = (f'<div class="top"><div class="kick">EXERCISE {idx}/{total_ex}</div><div class="name h">{e(ex["name"])}</div></div>'
            + _img_block(img_path, ex["name"])
            + f'<div class="stat"><span class="pill">{e(ex["sets"])} SETS<i>|</i>{e(ex["reps"])} {e(ex.get("reps_label", "REPS"))}<i>|</i>{e(ex["rest"])} REST</span></div>'
            + f'<div class="mus">Primary: {prim} &nbsp;&bull;&nbsp; Secondary: {sec}</div>'
            + f'<div class="cols"><div class="col good"><h3>GOOD FORM</h3><ul>{good}</ul></div>'
            + f'<div class="col bad"><h3>BAD FORM</h3><ul>{bad}</ul></div></div>')
    return _page(body, style, page, total_pages, EX_CSS.replace("__HEAD__", FONT_STACK))


def cover_slide(p, style, page, total_pages, img_path=None):
    css = """
.k{position:absolute;left:80px;top:100px;font-size:30px;letter-spacing:9px;font-weight:700;color:var(--accent)}
.t{position:absolute;left:80px;right:80px;top:170px;font-size:132px}
.t span{color:var(--accent)}
.s{position:absolute;left:80px;right:80px;top:640px;font-size:38px;line-height:1.4;color:var(--muted);font-weight:500}
.imgbox{top:760px;height:330px}
.swipe{position:absolute;right:80px;bottom:140px;font-size:34px;font-weight:700;color:var(--accent)}
"""
    css = EX_CSS.replace("__HEAD__", FONT_STACK).split(".stat")[0] + css
    body = (f'<div class="k">{e(p.get("muscle","").upper())} GUIDE</div>'
            f'<div class="t h">{e(p["title"])}</div><div class="s">{e(p.get("subtitle",""))}</div>'
            + _img_block(img_path, p.get("muscle", "muscle"))
            + '<div class="swipe">SWIPE &rarr;</div>')
    return _page(body, style, page, total_pages, css)


def mistakes_slide(p, style, page, total_pages):
    css = """
.t{position:absolute;left:80px;right:80px;top:90px;font-size:92px}
.l{position:absolute;left:80px;right:80px;top:330px}
.m{display:flex;gap:22px;margin-bottom:26px;font-size:36px;line-height:1.3;font-weight:600}
.m:before{content:"\\2717";color:#ff4d4d;font-weight:800;font-size:44px}
"""
    ms = "".join(f'<div class="m">{e(x)}</div>' for x in p.get("mistakes", [])[:5])
    body = f'<div class="t h">Ye galtiyan mat karo</div><div class="l">{ms}</div><div class="disc">{DISCLAIMER}</div>'
    return _page(body, style, page, total_pages, css)


def cta_slide(p, style, page, total_pages):
    css = """
.c{position:absolute;left:80px;right:80px;top:300px;text-align:center}
.c1{font-size:120px}.c1 span{color:var(--accent)}
.c2{font-size:40px;line-height:1.5;margin-top:50px;color:var(--muted);font-weight:500}
.c3{margin-top:60px}
"""
    body = ('<div class="c"><div class="c1 h">Save karo.<br><span>Dost ko bhejo.</span></div>'
            f'<div class="c2">{e(p.get("cta_line","Kal gym me kaam aayega. Aisi roz ki guide ke liye follow karo."))}</div>'
            '<div class="c3"><span class="pill">FOLLOW @ABULKALAMKINETIX</span></div></div>')
    return _page(body, style, page, total_pages, css)


# ---------------------------------------------------------------- driver
def render_html_list(htmls, out_paths):
    from playwright.sync_api import sync_playwright
    chrome = pathlib.Path("/usr/bin/google-chrome")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=str(chrome)) if chrome.exists() else pw.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        for h, out in zip(htmls, out_paths):
            pg.set_content(h, wait_until="load")
            pg.wait_for_timeout(250)
            pg.screenshot(path=str(out))
        b.close()


def build_slides(slot, content, style, images=None):
    """Return list of html strings for the post."""
    images = images or {}
    if slot == "motivation":
        return [legend(content, style, images) if content.get("legend") else motivation(content, style, images)]
    if slot == "practical":
        return [guide(content, style, images)]
    if slot == "guide3d":
        exs = content["exercises"][:3]
        total = 2 + len(exs) + 1  # cover + exercises + mistakes + cta
        out = [cover_slide(content, style, 1, total, images.get("cover"))]
        for n, ex in enumerate(exs, 1):
            out.append(exercise_slide(ex, n, len(exs), style, n + 1, total, images.get(f"ex{n}")))
        out.append(mistakes_slide(content, style, total - 1, total))
        out.append(cta_slide(content, style, total, total))
        return out
    raise ValueError(slot)

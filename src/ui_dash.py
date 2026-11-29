"""
ui_dash.py

The Dashboard page: accuracy trend, model performance, and recent activity.
Pure functions that return one-line-per-block HTML/SVG. No Streamlit imports, and every
number passed in comes from the saved results or the current session. Nothing is invented.
"""

import html

from ui_strip import INK, RUST, SERIF

SERIES = [RUST, "#4A423D", "#B9B0A6", "#DCCDB9", "#8C7A6B"]


def _short(n):
    return f"{n // 1000}K" if n >= 1000 else str(n)


def empty_html(msg):
    return f'<div class="empty">{html.escape(msg)}</div>'


def trend_svg(series, xs, title="Accuracy trends", note=""):
    """series: {name: [value 0..1 or None per x]}; xs: list of token lengths."""
    if not series or not xs:
        return panel(title, empty_html("Run the experiment to see accuracy by text length."))
    W, H, L, R, T, B = 640, 230, 42, 14, 14, 30
    iw, ih = W - L - R, H - T - B
    px = lambda i: L + (iw * (i / (len(xs) - 1)) if len(xs) > 1 else iw / 2)
    py = lambda v: T + ih * (1 - v)
    g = ""
    for v in (0, .25, .5, .75, 1):
        g += (f'<line x1="{L}" x2="{W - R}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="rgba(31,26,23,.10)"/>'
              f'<text x="{L - 8}" y="{py(v) + 4:.1f}" text-anchor="end" class="ax">{int(v * 100)}%</text>')
    for i, x in enumerate(xs):
        g += f'<text x="{px(i):.1f}" y="{H - 8}" text-anchor="middle" class="ax">{_short(x)}</text>'
    lines, legend = "", ""
    for k, (name, vals) in enumerate(series.items()):
        col = SERIES[k % len(SERIES)]
        pts = [(px(i), py(v)) for i, v in enumerate(vals) if v is not None]
        if not pts:
            continue
        if k == 0 and len(pts) > 1:
            area = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            lines += (f'<polygon points="{pts[0][0]:.1f},{py(0):.1f} {area} {pts[-1][0]:.1f},{py(0):.1f}" fill="url(#ar)"/>')
        if len(pts) > 1:
            lines += (f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{col}" '
                      f'stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
        lines += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{col}" stroke="#FBF7F2" stroke-width="1.5"/>' for x, y in pts)
        legend += f'<span><i style="background:{col}"></i>{html.escape(name)}</span>'
    svg = (f'<svg viewBox="0 0 {W} {H}" class="trend" role="img" aria-label="Accuracy by text length">'
           f'<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RUST}" stop-opacity=".22"/>'
           f'<stop offset="1" stop-color="{RUST}" stop-opacity="0"/></linearGradient></defs>{g}{lines}</svg>')
    cap = f'<div class="pcap">{html.escape(note)}</div>' if note else ""
    return panel(title, f'{svg}<div class="legend">{legend}</div>{cap}')


def perf_html(bars):
    """bars: [(model, accuracy 0..1, n)] best first."""
    if not bars:
        return panel("Model performance", empty_html("No saved results yet."))
    out = ""
    for k, (name, acc, n) in enumerate(bars[:5]):
        col = ["#C9502B", "#4A423D", "#B9B0A6", "#E3D6C5", "#8C7A6B"][k]
        out += (f'<div class="bar"><div class="bv">{acc * 100:.1f}%</div>'
                f'<div class="bt"><div class="bf" style="height:{max(acc, .02) * 100:.1f}%;background:{col}"></div></div>'
                f'<div class="bn">{html.escape(name)}<small>{n} trials</small></div></div>')
    return panel("Model performance", f'<div class="bars">{out}</div>')


def activity_html(rows):
    """rows: [{"model", "what", "state": ok|miss|fail, "badge"}], newest first."""
    if not rows:
        return panel("Recent activity", empty_html("Run a test and it will show up here."))
    li = ""
    for r in rows[:4]:
        li += (f'<li><i class="d s-{r["state"]}"></i><b>{html.escape(r["model"])}</b>'
               f'<span>{html.escape(r["what"])}</span><em class="bg s-{r["state"]}">{html.escape(r["badge"])}</em></li>')
    return panel("Recent activity", f'<ul class="act">{li}</ul>')


def panel(title, body):
    return f'<div class="panel"><h3>{html.escape(title)}</h3>{body}</div>'


def dash_grid(trend, perf, how, act):
    return f'<div class="dgrid"><div class="c1">{trend}</div><div class="c2">{perf}</div><div class="c1">{how}</div><div class="c2">{act}</div></div>'


def page_head(title, lead):
    return (f'<div class="phead"><span class="eyebrow"><i></i>AI Evaluation Lab</span>'
            f'<h1>{html.escape(title)}</h1><p class="lead">{html.escape(lead)}</p></div>')


CSS = """
.dgrid { display: grid; grid-template-columns: 1.9fr 1fr; gap: 14px; margin: 0 0 1.2rem 0; }
.dgrid { align-items: stretch; }
.dgrid .how { margin: 0; height: 100%; box-sizing: border-box; align-content: center; }
.panel { background: #FBF7F2; border: 1px solid rgba(31,26,23,.07); border-radius: 18px; padding: 18px 22px; box-shadow: 0 8px 26px rgba(60,40,20,.06); height: 100%; box-sizing: border-box; }
.panel h3 { font-family: __SERIF__; font-size: 1.15rem; margin: 0 0 .8rem 0; padding: 0 0 0 10px; border-left: 3px solid #C9502B; line-height: 1.1; }
svg.trend { width: 100%; height: auto; display: block; } svg.trend .ax { font: 11px ui-monospace, Consolas, monospace; fill: rgba(31,26,23,.6); }
.legend { display: flex; gap: 18px; flex-wrap: wrap; justify-content: center; font-size: .78rem; margin-top: 4px; }
.legend i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
.pcap { font-size: .75rem; opacity: .6; text-align: center; margin-top: 6px; }
.empty { opacity: .6; padding: 2.2rem 0; text-align: center; font-size: .92rem; }
.bars { display: flex; gap: 14px; align-items: flex-end; justify-content: space-around; height: 230px; }
.bar { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; min-width: 0; }
.bar .bv { font: 600 .85rem ui-monospace, Consolas, monospace; margin-bottom: 4px; }
.bar .bt { flex: 1; width: 100%; max-width: 64px; display: flex; align-items: flex-end; border-bottom: 1px solid rgba(31,26,23,.15); }
.bar .bf { width: 100%; border-radius: 4px 4px 0 0; }
.bar .bn { font-size: .72rem; text-align: center; margin-top: 8px; line-height: 1.2; word-break: break-word; }
.bar .bn small { display: block; opacity: .55; font-size: .66rem; }
.act { list-style: none; margin: 0; padding: 0; }
.act li { display: grid; grid-template-columns: 10px minmax(0,auto) minmax(0,1fr) auto; gap: 10px; align-items: center; padding: 8px 0; border-bottom: 1px solid rgba(31,26,23,.08); font-size: .8rem; }
.act li:last-child { border-bottom: 0; }
.act li b { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 150px; }
.act li span { opacity: .6; font-size: .72rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.act .d { width: 8px; height: 8px; border-radius: 50%; align-self: center; padding: 0; border: 0; }
.act .d.s-ok { background: #4E7A47; } .act .d.s-miss { background: #C9502B; } .act .d.s-fail { background: #8E2A14; }
.bg { font-style: normal; font: 600 .74rem ui-monospace, Consolas, monospace; padding: 3px 9px; border-radius: 6px; }
.bg.s-ok { background: rgba(78,122,71,.14); color: #3F6639; } .bg.s-miss { background: rgba(201,80,43,.14); color: #A9401F; } .bg.s-fail { background: rgba(142,42,20,.14); color: #8E2A14; }
.phead { margin: .2rem 0 1.2rem 0; }
.phead h1 { font: 600 clamp(2rem, 3.4vw, 2.9rem)/1.05 __SERIF__; letter-spacing: -.02em; margin: .8rem 0 .5rem 0; padding: 0; }
.phead .lead { font-size: 1.02rem; opacity: .7; margin: 0; }
@media (max-width: 1000px) { .dgrid { grid-template-columns: 1fr; } }
"""
CSS = CSS.replace("__SERIF__", SERIF)
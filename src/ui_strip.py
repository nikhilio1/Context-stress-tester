"""
ui_strip.py

Look and feel for the app, with no Streamlit imports so it can be tested alone.

- CSS: the "lab notebook" theme.
- strip_html(): the "document strip". A long text seen edge-on as a row of ticks,
  with a marker wherever a fact is hidden. While a request runs, a scan line
  sweeps across it. When the answer arrives, each marker turns found or missed.
  It is plain HTML and CSS (no JavaScript), so it renders anywhere markdown does.
"""

import html

PAPER, PAPER2, INK, RUST = "#FBF7F2", "#F1E8DB", "#1F1A17", "#C9502B"   # PAPER = card / chart surface
BG = "#F4EDE3"                                                             # page background
GREEN, FAIL = "#4E7A47", "#8E2A14"   # found = green, request failed = deep red
SERIF = '"Playfair Display", "Iowan Old Style", Georgia, serif'
SANS = 'Inter, "Segoe UI", system-ui, -apple-system, sans-serif'
MONO = 'ui-monospace, "Cascadia Mono", Consolas, monospace'

FONT_URL = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:wght@500;600;700&display=swap"

_CSS = """
@import url('__FONT_URL__');
.stApp { background: radial-gradient(1200px 500px at 85% -5%, rgba(201,80,43,.10), transparent 60%),
                     linear-gradient(180deg, __BG__ 0%, #EFE5D8 100%); color: __INK__; font-family: __SANS__; }
.block-container { max-width: 1180px; padding-top: 1.6rem; }
footer { visibility: hidden; }
h1, h2, h3, h4 { font-family: __SERIF__; font-weight: 600; letter-spacing: -0.01em; color: __INK__; }
h2 { font-size: 1.55rem; } h3 { font-size: 1.25rem; }
p, label, li, span, .stMarkdown { font-family: __SANS__; }
code, pre, [data-testid="stMetricValue"] { font-family: __MONO__; }
hr { border-top: 1px solid __INK__; opacity: .12; }

/* ---- sidebar */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #FAF5EE 0%, #F3EADF 100%); border-right: 1px solid rgba(31,26,23,.08); }
.brand { display: flex; gap: 12px; align-items: flex-start; margin: .2rem 0 1.1rem 0; }
.brand svg { width: 46px; height: 46px; flex: none; }
.brand .nm { font: 600 1.45rem/1.05 __SERIF__; letter-spacing: -.01em; }
.brand .tg { font: 10px __MONO__; letter-spacing: .16em; text-transform: uppercase; opacity: .6; margin-top: 8px; }
.side-h { font: 11px __MONO__; letter-spacing: .14em; text-transform: uppercase; opacity: .6; margin: .4rem 0 .3rem 0; }
.side-card em { color: __RUST__; font-family: __SERIF__; font-size: 1rem; }

/* ---- hero */
.hero { display: flex; justify-content: space-between; align-items: center; gap: 2rem; margin: .2rem 0 1.2rem 0; }
.hero .txt { flex: 1 1 520px; min-width: 0; }
.eyebrow { display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px;
           background: rgba(255,255,255,.6); border: 1px solid rgba(31,26,23,.06);
           font: 11px __MONO__; letter-spacing: .16em; text-transform: uppercase; }
.eyebrow i { width: 7px; height: 7px; border-radius: 50%; background: __RUST__; }
.hero h1 { font-family: __SERIF__; font-weight: 700; font-size: clamp(2.3rem, 4.4vw, 4rem); line-height: 1.02; letter-spacing: -.022em;
           margin: 1rem 0 .9rem 0; padding: 0; color: __INK__; }
.hero .lead { font-size: 1.12rem; opacity: .72; margin: 0 0 .7rem 0; }
.hero .pull { border-left: 3px solid __RUST__; padding-left: 12px; font-family: __SERIF__; font-size: 1.02rem; }
.hero .pull b { color: __RUST__; font-weight: 600; }
.art { position: relative; width: 380px; height: 270px; flex: none; }
.art .orbit { position: absolute; inset: 14px -10px 0 6px; border: 1px solid rgba(31,26,23,.14); border-radius: 50%; transform: rotate(-8deg); }
.art .pg { position: absolute; top: 34px; left: calc(var(--i) * 38px); width: 130px; height: 190px; border-radius: 8px;
           background: linear-gradient(160deg, rgba(255,255,255,.85), rgba(190,175,158,.55));
           box-shadow: 0 10px 26px rgba(60,40,20,.16);
           transform: perspective(800px) rotateY(-42deg) rotateZ(-3deg) translateY(calc(var(--i) * -7px)); }
.art .pg::before { content: ""; position: absolute; inset: 20px 14px;
                   background: repeating-linear-gradient(rgba(31,26,23,.2) 0 2px, transparent 2px 11px); border-radius: 2px; }
.art .pg.hot { background: linear-gradient(160deg, rgba(255,222,205,.95), rgba(201,80,43,.55)); }
.art .needle { position: absolute; left: 96px; top: 98px; padding: 6px 12px; border-radius: 6px; background: __RUST__; color: #fff;
               font: 700 10px __MONO__; letter-spacing: .12em; transform: rotate(-9deg); box-shadow: 0 8px 18px rgba(201,80,43,.4); }
.art .spark { position: absolute; right: -6px; top: 36px; width: 34px; height: 34px; }

/* ---- stat cards */
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin: 1rem 0 1.2rem 0; }
.card { display: flex; gap: 14px; align-items: center; padding: 16px 18px; border-radius: 16px; background: __PAPER__;
        border: 1px solid rgba(31,26,23,.07); box-shadow: 0 8px 26px rgba(60,40,20,.06); min-width: 0; }
.card svg { width: 34px; height: 34px; flex: none; stroke: __RUST__; fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
.card .lab { font-size: .85rem; opacity: .7; }
.card .num { font: 600 1.85rem/1.1 __SERIF__; }
.card .num.sm { font-size: 1.2rem; }
.card .sub2 { font-size: .74rem; opacity: .55; margin-top: 2px; }

/* ---- dark "how it works" panel */
.how { display: grid; grid-template-columns: 1.15fr 1fr; gap: 2rem; padding: 18px 32px; border-radius: 18px; color: #F3EADF; margin: .4rem 0 1.4rem 0;
       background: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 700 260' preserveAspectRatio='none'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' x2='1'%3E%3Cstop offset='0' stop-color='%23E8683A' stop-opacity='0'/%3E%3Cstop offset='.35' stop-color='%23E8683A' stop-opacity='.95'/%3E%3Cstop offset='1' stop-color='%23C9502B' stop-opacity='0'/%3E%3C/linearGradient%3E%3Cfilter id='b1'%3E%3CfeGaussianBlur stdDeviation='9'/%3E%3C/filter%3E%3Cfilter id='b2'%3E%3CfeGaussianBlur stdDeviation='3'/%3E%3C/filter%3E%3C/defs%3E%3Cg fill='none' stroke='url(%23g)' stroke-linecap='round'%3E%3Cpath d='M0 230 C110 120 230 250 360 150 S560 70 700 120' stroke-width='34' opacity='.55' filter='url(%23b1)'/%3E%3Cpath d='M0 200 C130 100 240 230 370 130 S570 50 700 100' stroke-width='14' opacity='.8' filter='url(%23b2)'/%3E%3Cpath d='M0 215 C120 110 235 240 365 140 S565 60 700 110' stroke-width='2'/%3E%3Cpath d='M0 186 C125 92 245 215 372 118 S575 40 700 88' stroke-width='1.2' opacity='.7'/%3E%3Cpath d='M0 244 C115 140 225 262 358 164 S555 84 700 136' stroke-width='1' opacity='.5'/%3E%3C/g%3E%3C/svg%3E") left bottom / 60% 100% no-repeat, radial-gradient(420px 200px at 12% 0%, rgba(201,80,43,.32), transparent 65%),
                   linear-gradient(135deg, #2A201B, #14100E);
       box-shadow: 0 16px 40px rgba(30,20,10,.25); overflow: hidden; }
.how .k { font: 11px __MONO__; letter-spacing: .16em; text-transform: uppercase; opacity: .9; }
.how .k i { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: __RUST__; margin-right: 8px; }
.how h2 { color: #FBF3E9; font: 700 1.6rem/1.08 __SERIF__; letter-spacing: -.015em; margin: .4rem 0 .4rem 0; padding: 0; }
.how p { opacity: .78; font-size: .88rem; max-width: 38ch; margin: 0; line-height: 1.35; }
.how ol { list-style: none; margin: 0; padding: 0 0 0 26px; border-left: 1px solid rgba(255,255,255,.2); position: relative; align-self: center; }
.how li { padding: 4px 0; position: relative; display: flex; align-items: baseline; gap: 18px; }
.how li::before { content: ""; position: absolute; left: -30px; top: 12px; width: 7px; height: 7px; border-radius: 50%; background: rgba(255,255,255,.35); }
.how li:first-child::before { background: __RUST__; box-shadow: 0 0 10px __RUST__; }
.how li b { font: 400 .95rem __MONO__; opacity: .6; }
.how li span { font-size: .98rem; }

/* ---- controls */
.stButton > button, .stDownloadButton > button { border-radius: 999px; border: 1px solid rgba(31,26,23,.25); background: __PAPER__; color: __INK__; padding: .45rem 1.3rem; }
.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {
    background: __INK__; border-color: __INK__; color: #FBF3E9; box-shadow: 0 8px 20px rgba(31,26,23,.22); }
.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover { background: __RUST__; border-color: __RUST__; }
div[data-baseweb="input"], div[data-baseweb="select"] > div, div[data-baseweb="textarea"] { border-radius: 12px !important; background: rgba(255,255,255,.7) !important; }
[data-testid="stFileUploaderDropzone"] { border-radius: 14px; background: rgba(255,255,255,.55); }
[data-testid="stExpander"] { border-radius: 14px; border: 1px solid rgba(31,26,23,.08); background: __PAPER__; }
[data-testid="stMetric"] { background: __PAPER__; border: 1px solid rgba(31,26,23,.07); border-radius: 16px; padding: 12px 16px; box-shadow: 0 8px 26px rgba(60,40,20,.05); }
[data-testid="stMetricLabel"] { text-transform: uppercase; letter-spacing: .06em; font-size: .72rem; opacity: .7; }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
[data-testid="stImage"] img { background: __PAPER__; border-radius: 16px; border: 1px solid rgba(31,26,23,.07); box-shadow: 0 8px 26px rgba(60,40,20,.06); padding: 6px; }
[data-testid="stAlert"] { border-radius: 14px; }

/* ---- tabs as pills */
[data-baseweb="tab-list"] { gap: 8px; background: rgba(255,255,255,.5); padding: 6px; border-radius: 999px; width: fit-content;
                            border: 1px solid rgba(31,26,23,.07); }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }
button[data-baseweb="tab"] { border-radius: 999px; padding: .4rem 1.2rem; height: auto; background: transparent; }
button[data-baseweb="tab"] p { font: 500 .95rem __SANS__; }
button[data-baseweb="tab"][aria-selected="true"] { background: __INK__; }
button[data-baseweb="tab"][aria-selected="true"] p { color: #FBF3E9; }
[data-baseweb="tab-panel"] { padding-top: 1.2rem; }

.kicker { font: 11px __MONO__; letter-spacing: .14em; text-transform: uppercase; opacity: .7; margin: 1.4rem 0 .3rem 0; }
.kicker::before { content: ""; display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: __RUST__; margin-right: 8px; }
.note { border-left: 3px solid __RUST__; padding: .5rem 1rem; margin: .5rem 0 1rem 0; background: rgba(255,255,255,.5); border-radius: 0 12px 12px 0; }
.sub { font-size: 1.02rem; opacity: .8; margin: 0 0 .6rem 0; }

/* ---- document strip */
.strip { position: relative; height: 74px; margin: .5rem 0 .2rem 0; overflow: hidden; border-radius: 14px;
         border: 1px solid rgba(31,26,23,.08); background: __PAPER__; box-shadow: 0 8px 26px rgba(60,40,20,.05); }
.strip .ticks { position: absolute; inset: 0; display: flex; align-items: center; justify-content: space-between; padding: 0 10px; }
.strip .tick { display: block; width: 2px; background: __INK__; opacity: .26; border-radius: 1px; }
.strip .sweep { position: absolute; top: 0; bottom: 0; width: 9%; left: -9%; background: rgba(201,80,43,.14); border-right: 2px solid __RUST__;
                animation: strip-sweep 2.4s linear infinite; }
@keyframes strip-sweep { from { left: -9%; } to { left: 100%; } }
.strip .mk { position: absolute; top: 0; bottom: 0; width: 0; border-left: 2px dashed __INK__; }
.strip .mk.found { border-left: 3px solid __GREEN__; }
.strip .mk.missed { border-left: 3px solid __RUST__; }
.strip .mk.error { border-left: 3px dotted __FAIL__; }
.strip .mk-label { position: absolute; top: 4px; left: 6px; padding: 0 6px; background: __PAPER__; border-radius: 6px;
                   font: 11px __MONO__; color: __INK__; white-space: nowrap; }
.strip .mk.r .mk-label { left: auto; right: 6px; }
.strip .mk-label:empty { display: none; }
.strip .mk.found .mk-label::after { content: " found"; color: __GREEN__; }
.strip .mk.missed .mk-label::after { content: " missed"; color: __RUST__; }
.strip .mk.error .mk-label::after { content: " failed"; color: __FAIL__; }
.strip-cap { font: 12px __MONO__; opacity: .7; margin-bottom: .6rem; }

.fail { border-left: 4px solid __FAIL__; background: rgba(142,42,20,.07); padding: .6rem 1rem; margin: .4rem 0 1rem 0; border-radius: 0 12px 12px 0; }
.fail b { color: __FAIL__; }
.fail ul { margin: .3rem 0 .2rem 1.1rem; padding: 0; }
.fail .why { opacity: .75; font-size: .9rem; }
.vt { width: 100%; border-collapse: separate; border-spacing: 0; font-size: .93rem; margin: .5rem 0 1rem 0; background: __PAPER__;
      border: 1px solid rgba(31,26,23,.07); border-radius: 16px; overflow: hidden; box-shadow: 0 8px 26px rgba(60,40,20,.05); }
.vt th { text-align: left; font: 11px __MONO__; letter-spacing: .1em; text-transform: uppercase; opacity: .65;
         border-bottom: 1px solid rgba(31,26,23,.12); padding: 10px 12px; background: rgba(241,232,219,.6); }
.vt td { padding: 9px 12px; border-bottom: 1px solid rgba(31,26,23,.07); vertical-align: top; }
.vt tr:last-child td { border-bottom: 0; }
.vt .v { font: 700 13px __MONO__; white-space: nowrap; }
.vt .v.ok { color: __GREEN__; } .vt .v.miss { color: __RUST__; } .vt .v.fail { color: __FAIL__; }

/* ---- sidebar: mountain, menu, model picker */
[data-testid="stSidebar"] { position: relative; }
[data-testid="stSidebar"]::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 350px; pointer-events: none; z-index: 0;
    background: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 280 350' preserveAspectRatio='none'%3E%3Cdefs%3E%3ClinearGradient id='p' x1='0' y1='0' x2='0' y2='1'%3E%3Cstop offset='0' stop-color='%23FFFFFF' stop-opacity='.9'/%3E%3Cstop offset='.5' stop-color='%23E9DDCF'/%3E%3Cstop offset='1' stop-color='%23C8B7A5'/%3E%3C/linearGradient%3E%3ClinearGradient id='m' x1='0' y1='0' x2='0' y2='1'%3E%3Cstop offset='0' stop-color='%239A8573'/%3E%3Cstop offset='.35' stop-color='%234B3D34'/%3E%3Cstop offset='1' stop-color='%231B1411'/%3E%3C/linearGradient%3E%3ClinearGradient id='f' x1='0' y1='0' x2='0' y2='1'%3E%3Cstop offset='0' stop-color='%232A201C'/%3E%3Cstop offset='1' stop-color='%230E0A09'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath d='M0 245 C40 222 92 190 142 160 C196 128 242 78 280 8 V350 H0Z' fill='url(%23p)'/%3E%3Cpath d='M0 262 C30 212 72 150 98 112 C112 94 128 96 142 112 C176 150 222 196 280 208 V350 H0Z' fill='url(%23m)'/%3E%3Cpath d='M98 112 C72 150 30 212 0 262' fill='none' stroke='%23fff' stroke-opacity='.28' stroke-width='1.2'/%3E%3Cpath d='M142 112 C176 150 222 196 280 208' fill='none' stroke='%23fff' stroke-opacity='.10' stroke-width='1'/%3E%3Cpath d='M0 300 C60 278 120 262 190 282 C232 294 262 290 280 286 V350 H0Z' fill='url(%23f)'/%3E%3C/svg%3E") left bottom / 100% 100% no-repeat; }
[data-testid="stSidebar"] > div:first-child, [data-testid="stSidebarContent"] { position: relative; z-index: 1; background: transparent; }
[data-testid="stSidebarHeader"] { padding: .6rem 1rem 0 1rem; height: auto; min-height: 0; }
[data-testid="stSidebarUserContent"] { padding: .2rem 1.3rem 1rem 1.3rem; }
[data-testid="stSidebar"] hr { margin: 1rem 0; opacity: .1; }
.side-h { margin: 1.3rem 0 .5rem 0; }
.st-key-nav { margin-top: .2rem; }
.st-key-nav [role="radiogroup"] { gap: 6px !important; }
.st-key-nav label { box-sizing: border-box; width: 100%; margin: 0; padding: 12px 16px; border-radius: 12px; cursor: pointer; display: flex; align-items: center; gap: 0; transition: background .15s; }
.st-key-nav label > div:first-child { display: none !important; }
.st-key-nav label::before { content: ""; width: 19px; height: 19px; margin-right: 14px; flex: none; background: currentColor;
    -webkit-mask: var(--ic) center / contain no-repeat; mask: var(--ic) center / contain no-repeat; }
.st-key-nav [role="radiogroup"] > :nth-child(1) label, .st-key-nav [role="radiogroup"] > label:nth-child(1) { --ic: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 11l9-8 9 8'/%3E%3Cpath d='M5 10v10h5v-6h4v6h5V10'/%3E%3C/svg%3E"); }
.st-key-nav [role="radiogroup"] > :nth-child(2) label, .st-key-nav [role="radiogroup"] > label:nth-child(2) { --ic: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M7 4l13 8-13 8z'/%3E%3C/svg%3E"); }
.st-key-nav [role="radiogroup"] > :nth-child(3) label, .st-key-nav [role="radiogroup"] > label:nth-child(3) { --ic: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 3h9l4 4v14H6z'/%3E%3Cpath d='M14 3v5h5M9 13h7M9 17h7'/%3E%3C/svg%3E"); }
.st-key-nav [role="radiogroup"] > :nth-child(4) label, .st-key-nav [role="radiogroup"] > label:nth-child(4) { --ic: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 20V10M10 20V4M16 20v-7M22 20H2'/%3E%3C/svg%3E"); }
.st-key-nav label p { font: 500 .98rem __SANS__; color: inherit; margin: 0; }
.st-key-nav label:hover { background: rgba(31,26,23,.06); }
.st-key-nav label:has(input:checked) { background: __INK__; color: #FBF3E9; box-shadow: 0 8px 20px rgba(31,26,23,.2); }
.st-key-model_pick label p { font: 500 .85rem __MONO__; }
.side-foot { position: fixed; left: 18px; bottom: 22px; width: 296px; z-index: 5; }
.side-card { position: relative; margin: 0 0 14px 0; padding: 14px 16px 14px 16px; border-radius: 14px; background: rgba(251,247,242,.9);
    border: 1px solid rgba(31,26,23,.06); font-size: .9rem; line-height: 1.35; box-shadow: 0 6px 18px rgba(60,40,20,.06); }
.side-card::before { content: ""; display: block; width: 38px; height: 19px; margin-bottom: 8px; background: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 20' fill='none' stroke='%23C9502B' stroke-width='1.6' stroke-linecap='round'%3E%3Cpath d='M2 16 C8 4 14 4 20 12 S32 16 38 6'/%3E%3C/svg%3E") left center / contain no-repeat; }
.side-pill { position: relative; margin: 0; padding: 11px 44px 11px 16px; border-radius: 12px; background: rgba(36,28,24,.78); color: #F3EADF;
    border: 1px solid rgba(255,255,255,.08); backdrop-filter: blur(4px); font-size: .82rem; }
.side-pill::after { content: ""; position: absolute; right: 14px; top: 50%; width: 20px; height: 20px; transform: translateY(-50%); background: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23F3EADF' stroke-width='1.4' stroke-linecap='round'%3E%3Cpath d='M10 3v6M7 6h6M17 11v8M13 15h8M6 15v4M4 17h4'/%3E%3C/svg%3E") center / contain no-repeat; }
.side-pill b { display: block; font-weight: 600; } .side-pill span { opacity: .65; font-size: .74rem; }
.side-pill i { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: __RUST__; margin-right: 8px; }
@media (max-height: 840px) { .side-foot { display: none; } }

/* ---- chips: the x only shows when you hover, focus or press the chip */
[data-baseweb="tag"] [role="presentation"], [data-baseweb="tag"] svg, [data-baseweb="tag"] [aria-hidden="true"] {
    width: 0 !important; min-width: 0 !important; max-width: 0 !important; margin: 0 !important; padding: 0 !important; opacity: 0 !important;
    overflow: hidden !important; transition: all .15s; }
[data-baseweb="tag"]:hover [role="presentation"], [data-baseweb="tag"]:focus-within [role="presentation"], [data-baseweb="tag"]:active [role="presentation"],
[data-baseweb="tag"]:hover svg, [data-baseweb="tag"]:focus-within svg, [data-baseweb="tag"]:active svg,
[data-baseweb="tag"]:hover [aria-hidden="true"], [data-baseweb="tag"]:focus-within [aria-hidden="true"], [data-baseweb="tag"]:active [aria-hidden="true"] {
    width: 14px !important; max-width: 14px !important; margin-left: 6px !important; opacity: 1 !important; }
[data-baseweb="tag"] { background: __RUST__ !important; border-radius: 8px !important; }

.fx-x { width: 0 !important; max-width: 0 !important; opacity: 0 !important; margin: 0 !important; padding: 0 !important; overflow: hidden !important; transition: all .15s; }
[data-baseweb="tag"]:hover .fx-x, [data-baseweb="tag"]:focus-within .fx-x, [data-baseweb="tag"]:active .fx-x { width: auto !important; max-width: 20px !important; opacity: 1 !important; margin-left: 6px !important; }
[data-baseweb="tag"] > :last-child:not(:first-child) { width: 0; max-width: 0; opacity: 0; margin: 0; padding: 0; overflow: hidden; transition: all .15s; }
[data-baseweb="tag"]:hover > :last-child:not(:first-child), [data-baseweb="tag"]:focus-within > :last-child:not(:first-child), [data-baseweb="tag"]:active > :last-child:not(:first-child) { width: auto; max-width: 20px; opacity: 1; margin-left: 6px; }

/* ---- pill pickers (several choices at once, no x marks) */
[data-testid="stPills"] button, button[data-testid^="stBaseButton-pills"] { border-radius: 999px !important; border: 1px solid rgba(31,26,23,.18) !important;
    background: rgba(255,255,255,.7) !important; color: __INK__ !important; padding: .3rem .95rem !important; font: 500 .9rem __MONO__ !important; transition: all .15s; }
[data-testid="stPills"] button:hover, button[data-testid^="stBaseButton-pills"]:hover { border-color: __RUST__ !important; }
button[data-testid="stBaseButton-pillsActive"] { background: __RUST__ !important; border-color: __RUST__ !important; color: #fff !important; box-shadow: 0 6px 16px rgba(201,80,43,.28); }
button[data-testid="stBaseButton-pillsActive"] p, button[data-testid="stBaseButton-pillsActive"] div { color: #fff !important; }

/* ---- keep Streamlit's own heading styles from overriding ours */
.hero h1, .phead h1 { font-family: __SERIF__ !important; font-weight: 700 !important; letter-spacing: -.022em !important; line-height: 1.02 !important; padding: 0 !important; }
.hero h1 { font-size: clamp(2.3rem, 4.4vw, 4rem) !important; }
.phead h1 { font-size: clamp(2rem, 3.4vw, 2.9rem) !important; }
.how h2, .panel h3 { font-family: __SERIF__ !important; }
[data-testid="stElementContainer"]:has(iframe[height="0"]), [data-testid="stElementContainer"]:has(iframe[srcdoc*="fx-fonts"]) { position: absolute; height: 0; margin: 0; overflow: hidden; }

@media (max-width: 900px) { .art { display: none; } .how { grid-template-columns: 1fr; } }
@media (max-width: 600px) { .strip .mk.found .mk-label::after, .strip .mk.missed .mk-label::after, .strip .mk.error .mk-label::after { content: ""; } }
@media (prefers-reduced-motion: reduce) { .strip .sweep { animation: none; left: 0; } }
"""

CSS = (_CSS.replace("__FONT_URL__", FONT_URL).replace("__SERIF__", SERIF).replace("__SANS__", SANS).replace("__MONO__", MONO)
       .replace("__INK__", INK).replace("__PAPER2__", PAPER2).replace("__PAPER__", PAPER).replace("__BG__", BG)
       .replace("__RUST__", RUST).replace("__GREEN__", GREEN).replace("__FAIL__", FAIL))


# ---------------------------------------------------------------- page furniture (all one-line HTML)
_LOGO = ('<svg viewBox="0 0 48 48" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round">'
         '<path d="M6 36 C14 10 32 6 40 12"/><path d="M10 40 C18 20 30 16 38 18" opacity=".5"/>'
         '<circle cx="40" cy="12" r="3.2" fill="%s" stroke="none"/></svg>') % (INK, RUST)


def brand_html():
    return (f'<div class="brand">{_LOGO}<div><div class="nm">Context<br>Stress Tester</div>'
            '<div class="tg">Test · Analyse · Compare</div></div></div>')


def side_foot_html():
    return ('<div class="side-foot"><div class="side-card">Needle in a haystack.<br><em>Find the truth.</em></div>'
            '<div class="side-pill"><b><i></i>Powered by LLMs</b><span>Built for better evaluation.</span></div></div>')


def hero_html():
    pages = "".join(f'<div class="pg{" hot" if i == 4 else ""}" style="--i:{i}"></div>' for i in range(7))
    spark = (f'<svg class="spark" viewBox="0 0 40 40"><path d="M20 2 C21 14 26 19 38 20 C26 21 21 26 20 38 '
             f'C19 26 14 21 2 20 C14 19 19 14 20 2Z" fill="{RUST}"/></svg>')
    return ('<div class="hero"><div class="txt"><span class="eyebrow"><i></i>AI Evaluation Lab</span>'
            '<h1>Context Window<br>Retrieval Stress Tester</h1>'
            '<p class="lead">Hide a fact in a long text, ask a model to find it, and see where it fails.</p>'
            '<div class="pull">Finding one fact is easy &mdash; finding <b>many</b> at once is much harder.</div></div>'
            f'<div class="art"><div class="orbit"></div>{pages}<div class="needle">THE NEEDLE &rarr;</div>{spark}</div></div>')


_ICONS = {
    "cube": '<svg viewBox="0 0 36 36"><path d="M18 4 L31 11 V25 L18 32 L5 25 V11 Z"/><path d="M5 11 L18 18 L31 11"/><path d="M18 18 V32"/></svg>',
    "chip": '<svg viewBox="0 0 36 36"><rect x="9" y="9" width="18" height="18" rx="3"/><rect x="14" y="14" width="8" height="8" rx="1"/>'
            '<path d="M13 4v5M18 4v5M23 4v5M13 27v5M18 27v5M23 27v5M4 13h5M4 18h5M4 23h5M27 13h5M27 18h5M27 23h5"/></svg>',
    "target": '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="13"/><circle cx="18" cy="18" r="8"/><circle cx="18" cy="18" r="3"/></svg>',
    "trophy": '<svg viewBox="0 0 36 36"><path d="M11 6h14v9a7 7 0 0 1-14 0Z"/><path d="M11 9H6v2a5 5 0 0 0 5 5M25 9h5v2a5 5 0 0 1-5 5"/><path d="M18 22v5M12 31h12"/></svg>',
}


def cards_html(stats):
    """Four summary cards. Every number comes from the saved results; nothing is invented."""
    st = stats or {}
    def card(icon, lab, num, sub="", small=False):
        return (f'<div class="card">{_ICONS[icon]}<div><div class="lab">{html.escape(lab)}</div>'
                f'<div class="num{" sm" if small else ""}">{html.escape(str(num))}</div>'
                + (f'<div class="sub2">{html.escape(sub)}</div>' if sub else "") + "</div></div>")
    acc = f'{st["accuracy"] * 100:.1f}%' if st else "–"
    return ('<div class="cards">'
            + card("cube", "Total evaluations", f'{st["trials"]:,}' if st else "–",
                   f'longest text {st["longest"]:,} tokens' if st else "run the experiment to fill this")
            + card("chip", "Models tested", st["models"] if st else "–")
            + card("target", "Average accuracy", acc, f'{st["misses"]} misses recorded' if st else "")
            + card("trophy", "Best performing model", st["best"] if st else "–",
                   f'{st["best_acc"] * 100:.1f}% accurate' if st else "", small=True)
            + "</div>")


def how_html():
    steps = ["Insert a fact", "Add it to a long context", "Ask the model", "Check the result"]
    li = "".join(f"<li><b>0{i}</b><span>{t}</span></li>" for i, t in enumerate(steps, 1))
    return ('<div class="how"><div><div class="k"><i></i>How it works</div><h2>The Needle<br>in the Haystack</h2>'
            "<p>We hide a specific fact inside a long context, and test how well models can retrieve it.</p></div>"
            f"<ol>{li}</ol></div>")


def _tick_heights(n=110):
    """Deterministic, irregular heights so the strip reads as lines of text."""
    return [6 + ((i * 37 + (i * i) % 11 * 13 + (i % 7) * 5) % 26) for i in range(n)]


def strip_html(markers=None, state="idle", caption=""):
    """
    markers: list of {"pos": 0-100, "status": pending|found|missed|error, "label": str}
    state:   idle | scanning | done | error  (only 'scanning' shows the sweep)
    Returns one line of HTML (no blank lines, so markdown never splits it).
    """
    ticks = "".join(f'<i class="tick" style="height:{h}px"></i>' for h in _tick_heights())
    marks = ""
    for m in markers or []:
        pos = min(max(float(m["pos"]), 0.0), 100.0)
        status = m.get("status", "pending")
        if status not in ("pending", "found", "missed", "error"):
            status = "pending"
        label = html.escape(str(m.get("label", "")))
        left = "calc(100% - 3px)" if pos >= 99.5 else f"{pos:.1f}%"   # keep the end marker inside the strip
        side = " r" if pos > 80 else ""                               # label sits left of the line near the end
        marks += f'<div class="mk {status}{side}" style="left:{left}"><span class="mk-label">{label}</span></div>'
    sweep = '<div class="sweep"></div>' if state == "scanning" else ""
    cap = f'<div class="strip-cap">{html.escape(caption)}</div>' if caption else ""
    safe_state = state if state in ("idle", "scanning", "done", "error") else "idle"
    return f'<div class="strip {safe_state}"><div class="ticks">{ticks}</div>{sweep}{marks}</div>{cap}'

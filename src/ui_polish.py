"""
ui_polish.py

Extra design details and the responsive rules (phone, tablet, laptop, big screen).
CSS only, no Streamlit imports. It is loaded last, so it can refine what the other files set.

Breakpoints (max-width unless noted):
  min 1600  big screens: wider page
  1100      small laptop / tablet landscape: tighter padding
  992       Streamlit turns the sidebar into a slide-over menu: hide the pinned sidebar footer
  768       tablet portrait: two-column cards, stacked panels
  640       phone: compact type, full-width buttons, tables scroll sideways
  380       small phone: one-column cards
Also: touch devices get 44px tap targets and 16px inputs (stops iOS zooming in on focus).
"""

from ui_strip import INK, RUST, SERIF

_CSS = """
/* ============ design details ============ */
/* floating icons sit behind every card, table and panel */
.panel, .how, .strip, .vt, .note, .fail, .hero .txt, .phead, .cards { position: relative; }
::selection { background: rgba(201,80,43,.28); }
html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
* { scrollbar-width: thin; scrollbar-color: rgba(31,26,23,.25) transparent; }
.stApp::before { content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background-image: radial-gradient(rgba(31,26,23,.10) 1px, transparent 1.3px); background-size: 22px 22px;
    -webkit-mask-image: linear-gradient(180deg, #000 0%, transparent 62%); mask-image: linear-gradient(180deg, #000 0%, transparent 62%); }
.block-container { padding-bottom: calc(3rem + env(safe-area-inset-bottom, 0px)); }
hr { border: 0 !important; height: 1px; opacity: 1 !important; margin: 1.6rem 0 !important;
    background: linear-gradient(90deg, transparent, rgba(31,26,23,.28) 18%, rgba(201,80,43,.55) 50%, rgba(31,26,23,.28) 82%, transparent); }
.hero h1::after { content: ""; display: block; width: 64px; height: 5px; border-radius: 99px; margin-top: .9rem;
    background: linear-gradient(90deg, __RUST__, #E8A25E); }
.phead h1::after { content: ""; display: block; width: 44px; height: 4px; border-radius: 99px; margin-top: .6rem;
    background: linear-gradient(90deg, __RUST__, #E8A25E); }
.eyebrow i { position: relative; }
.eyebrow i::after { content: ""; position: absolute; inset: -4px; border-radius: 50%; border: 1.5px solid __RUST__; opacity: 0; animation: pol-ping 2.4s ease-out infinite; }
@keyframes pol-ping { 0% { transform: scale(.5); opacity: .7; } 80%, 100% { transform: scale(1.6); opacity: 0; } }
.hero, .phead { animation: pol-up .5s ease-out both; }
.cards .card { animation: pol-up .5s ease-out both; }
.cards .card:nth-child(2) { animation-delay: .06s; } .cards .card:nth-child(3) { animation-delay: .12s; } .cards .card:nth-child(4) { animation-delay: .18s; }
@keyframes pol-up { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }

.card { position: relative; transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
.card::after { content: ""; position: absolute; top: 10px; right: 10px; width: 9px; height: 9px; opacity: .55;
    border-top: 1.5px solid __RUST__; border-right: 1.5px solid __RUST__; border-radius: 0 3px 0 0; }
.card:hover, .panel:hover { transform: translateY(-3px); box-shadow: 0 16px 36px rgba(60,40,20,.12); border-color: rgba(201,80,43,.3); }
.panel { transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
.card svg { padding: 7px; box-sizing: content-box; width: 26px; height: 26px; border-radius: 12px; background: rgba(201,80,43,.09); }
.card .num { background: linear-gradient(180deg, __INK__ 55%, #5A4A40); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }

.how { position: relative; }
.how::after { content: ""; position: absolute; right: -40px; top: -40px; width: 160px; height: 160px; border-radius: 50%; pointer-events: none;
    background: radial-gradient(circle, rgba(232,104,58,.28), transparent 68%); }

[data-testid="stMetric"] { position: relative; overflow: hidden; transition: transform .2s ease, box-shadow .2s ease; }
[data-testid="stMetric"]::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px; background: linear-gradient(90deg, __RUST__, transparent 70%); }
[data-testid="stMetric"]:hover { transform: translateY(-2px); box-shadow: 0 14px 30px rgba(60,40,20,.10); }

.main h4, [data-testid="stMain"] h4 { display: flex; align-items: center; gap: 10px; }
.main h4::before, [data-testid="stMain"] h4::before { content: ""; width: 4px; height: 1.05em; border-radius: 99px; background: __RUST__; flex: none; }
[data-testid="stMain"] h3 { padding-left: 12px; border-left: 3px solid __RUST__; line-height: 1.15; }

.stButton > button, .stDownloadButton > button { transition: transform .15s ease, box-shadow .15s ease, background .15s ease, border-color .15s ease; font-weight: 500; }
.stButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-1px); border-color: __RUST__; box-shadow: 0 8px 18px rgba(60,40,20,.12); }
.stButton > button:active, .stDownloadButton > button:active { transform: translateY(0) scale(.98); }
button[data-testid="stBaseButton-primary"]::after { content: "\\2192"; margin-left: .55rem; transition: transform .2s ease; display: inline-block; }
button[data-testid="stBaseButton-primary"]:hover::after { transform: translateX(4px); }
a:focus-visible, button:focus-visible, input:focus-visible, textarea:focus-visible, [role="radio"]:focus-visible, [data-baseweb="select"]:focus-within {
    outline: 2px solid __RUST__ !important; outline-offset: 2px; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"] > div:focus-within, div[data-baseweb="textarea"]:focus-within {
    box-shadow: 0 0 0 3px rgba(201,80,43,.20) !important; border-color: __RUST__ !important; }
[data-testid="stFileUploaderDropzone"] { border: 1.5px dashed rgba(31,26,23,.28); transition: border-color .2s, background .2s; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: __RUST__; background: rgba(255,255,255,.8); }
[data-testid="stExpander"] summary { padding: .6rem .9rem; }
[data-testid="stExpander"]:hover { border-color: rgba(201,80,43,.3); }
[data-testid="stImage"] img { max-width: 100%; height: auto; }
.st-key-nav label:has(input:checked)::after { content: ""; margin-left: auto; width: 7px; height: 7px; border-radius: 50%; background: __RUST__; box-shadow: 0 0 10px __RUST__; }
.st-key-nav label { transition: background .15s, transform .15s; } .st-key-nav label:hover { transform: translateX(2px); }
.brand svg { filter: drop-shadow(0 4px 8px rgba(201,80,43,.25)); }
.vt tbody tr { transition: background .15s; } .vt tbody tr:hover { background: rgba(201,80,43,.05); }
.act li { transition: background .15s; } .act li:hover { background: rgba(201,80,43,.04); }
.note, .fail { box-shadow: 0 6px 18px rgba(60,40,20,.05); }
[data-testid="stAlert"] { border: 1px solid rgba(31,26,23,.07); box-shadow: 0 6px 18px rgba(60,40,20,.05); }

/* ============ big screens ============ */
@media (min-width: 1600px) { .block-container { max-width: 1380px; } .hero h1 { font-size: 4.3rem !important; } .art { width: 430px; height: 300px; } }

/* ============ small laptop / tablet landscape ============ */
@media (max-width: 1100px) {
    .block-container { padding-left: 1.6rem !important; padding-right: 1.6rem !important; }
    .hero { gap: 1.2rem; } .art { width: 300px; height: 230px; transform-origin: right center; }
    .art .pg { width: 104px; height: 156px; left: calc(var(--i) * 30px); }
    .art .needle { left: 76px; top: 84px; }
    .how { padding: 18px 24px; gap: 1.4rem; }
}

/* ============ sidebar becomes a slide-over menu ============ */
@media (max-width: 992px) {
    .side-foot { display: none; }
    [data-testid="stSidebar"]::after { height: 240px; }
}

/* ============ floating icons stay, but quieter so they never fight the text ============ */
@media (max-width: 1240px) {
    .fl-layer { display: block !important; }
    .fl.g { opacity: .30 !important; } .fl.t { opacity: .22 !important; }
    .fl.s3 .gl svg { width: 44px !important; height: 44px !important; } .fl.s2 .gl svg { width: 34px !important; height: 34px !important; }
    .fl.s3 .gl img { height: 44px !important; } .fl.s2 .gl img { height: 34px !important; }
}
@media (max-width: 640px) {
    .fl .lb, .fl.t { display: none; }
    .fl.g { opacity: .18 !important; }
    .fl.s3 .gl svg { width: 34px !important; height: 34px !important; } .fl.s2 .gl svg { width: 26px !important; height: 26px !important; }
}

/* ============ tablet portrait ============ */
@media (max-width: 768px) {
    .block-container { padding-top: 1rem !important; }
    .hero { flex-direction: column; align-items: flex-start; }
    .hero .txt { flex: 0 0 auto; width: 100%; }
    .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
    .bars { height: 200px; gap: 10px; }
    .how { grid-template-columns: 1fr; }
    .how ol { border-left: 0; padding-left: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 2px 18px; }
    .how li::before { display: none; }
    [data-baseweb="tab-list"] { max-width: 100%; overflow-x: auto; flex-wrap: nowrap; scrollbar-width: none; }
    [data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
    button[data-baseweb="tab"] { white-space: nowrap; flex: none; }
}

/* ============ phone ============ */
@media (max-width: 640px) {
    .block-container { padding: .8rem .9rem calc(4rem + env(safe-area-inset-bottom, 0px)) .9rem !important; }
    .hero h1 { font-size: clamp(1.9rem, 9vw, 2.4rem) !important; margin: .8rem 0 .7rem 0; }
    .hero .lead { font-size: 1rem; } .hero .pull { font-size: .95rem; }
    .phead h1 { font-size: clamp(1.7rem, 8vw, 2.1rem) !important; }
    h2 { font-size: 1.3rem; } h3 { font-size: 1.1rem; }
    .eyebrow { font-size: 10px; padding: 5px 11px; }
    .card { padding: 12px 12px; gap: 10px; border-radius: 14px; }
    .card svg { width: 20px; height: 20px; padding: 6px; border-radius: 10px; }
    .card .num { font-size: 1.45rem; } .card .num.sm { font-size: 1rem; } .card .lab { font-size: .76rem; } .card .sub2 { font-size: .68rem; }
    .card::after { display: none; }
    .panel { padding: 14px 14px; border-radius: 16px; }
    .bars { height: 170px; } .bar .bn { font-size: .66rem; }
    .act li { grid-template-columns: 10px minmax(0, 1fr) auto; } .act li span { display: none; } .act li b { max-width: none; }
    .how { padding: 16px 16px; border-radius: 16px; } .how h2 { font-size: 1.35rem; } .how ol { grid-template-columns: 1fr; }
    .strip { height: 60px; border-radius: 12px; } .strip .tick { width: 1.5px; }
    .strip .mk-label { font-size: 10px; }
    .vt { display: block; overflow-x: auto; -webkit-overflow-scrolling: touch; font-size: .82rem; } .vt th, .vt td { min-width: 78px; padding: 8px 9px; }
    .stButton > button, .stDownloadButton > button { width: 100%; }
    [data-testid="stMetric"] { padding: 10px 12px; }
    [data-testid="stMetricValue"] { font-size: 1.5rem; }
    .note, .fail { padding: .5rem .8rem; }
    [data-testid="stImage"] img, [data-testid="stImage"] { border-radius: 12px; }
    [data-testid="stSidebarUserContent"] { padding: .2rem 1rem 1rem 1rem; }
    .brand .nm { font-size: 1.3rem; }
    [data-testid="stPills"] button, button[data-testid^="stBaseButton-pills"] { font-size: .82rem !important; padding: .28rem .8rem !important; }
}

/* ============ small phone ============ */
@media (max-width: 380px) {
    .cards { grid-template-columns: 1fr; }
    .hero h1 { font-size: 1.75rem !important; }
}

/* ============ landscape phones / short windows ============ */
@media (max-height: 520px) { [data-testid="stSidebar"]::after { display: none; } .hero { margin-top: 0; } }

/* ============ touch devices ============ */
@media (pointer: coarse) {
    .stButton > button, .stDownloadButton > button, button[data-baseweb="tab"] { min-height: 44px; }
    .st-key-nav label { min-height: 48px; }
    [data-testid="stPills"] button, button[data-testid^="stBaseButton-pills"] { min-height: 40px; }
    input, textarea, [data-baseweb="select"] div { font-size: 16px !important; }
    .card:hover, .panel:hover, [data-testid="stMetric"]:hover, .stButton > button:hover { transform: none; }
}
@media (prefers-reduced-motion: reduce) {
    .hero, .phead, .cards .card { animation: none; } .eyebrow i::after { animation: none; } html { scroll-behavior: auto; }
    .card, .panel, .stButton > button { transition: none; }
}
"""

CSS = _CSS.replace("__RUST__", RUST).replace("__INK__", INK).replace("__SERIF__", SERIF)

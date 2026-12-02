"""CSS for the Streamlit app. Colours are CSS variables in :root, so they are easy to change."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500&display=swap');

:root {
    --violet: #a78bfa; --cyan: #22d3ee; --pink: #f472b6;
    --green: #34d399; --red: #f87171; --amber: #fbbf24; --slate: #94a3b8;
    --glass: rgba(255,255,255,0.045); --glass-border: rgba(148,163,184,0.18);
}
html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }
.stApp {
    background:
        radial-gradient(1200px 600px at 10% -10%, rgba(124,58,237,0.22), transparent 60%),
        radial-gradient(900px 500px at 110% 10%, rgba(34,211,238,0.14), transparent 55%),
        #0b1020;
}
.block-container { padding-top: 1.6rem; max-width: 1240px; }
header[data-testid="stHeader"] { background: transparent; }

/* Hero */
.hero {
    position: relative; overflow: hidden; border-radius: 22px; padding: 2.2rem 2.4rem;
    background: linear-gradient(120deg, rgba(124,58,237,0.35), rgba(34,211,238,0.22) 60%, rgba(244,114,182,0.2));
    border: 1px solid var(--glass-border); margin-bottom: 1.6rem;
    box-shadow: 0 20px 60px -20px rgba(124,58,237,0.5);
}
.hero::after {
    content: ""; position: absolute; inset: -40%;
    background: conic-gradient(from 0deg, transparent, rgba(255,255,255,0.08), transparent 35%);
    animation: spin 14s linear infinite; pointer-events: none;
}
@keyframes spin { to { transform: rotate(360deg); } }
.hero h1 {
    font-size: 2.6rem; font-weight: 800; margin: 0; letter-spacing: -0.02em;
    background: linear-gradient(90deg, #fff, var(--cyan), var(--pink), #fff);
    background-size: 250% auto; -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; animation: shine 6s linear infinite;
}
@keyframes shine { to { background-position: 250% center; } }
.hero p { margin: 0.55rem 0 0 0; color: #cbd5e1; font-size: 1.05rem; position: relative; z-index: 1; }
.hero .badges { margin-top: 1rem; position: relative; z-index: 1; }
.badge {
    display: inline-block; margin-right: 0.45rem; padding: 0.25rem 0.75rem; border-radius: 999px;
    font-size: 0.78rem; font-weight: 600; color: #e9d5ff; background: rgba(15,23,42,0.55);
    border: 1px solid rgba(167,139,250,0.45);
}

/* Glass cards */
.glass {
    background: var(--glass); border: 1px solid var(--glass-border); border-radius: 18px;
    padding: 1.1rem 1.3rem; backdrop-filter: blur(12px);
    transition: transform .2s, border-color .2s, box-shadow .2s;
}
.glass:hover { transform: translateY(-2px); border-color: rgba(167,139,250,0.5); box-shadow: 0 12px 32px -16px rgba(124,58,237,0.6); }
.kpi .k-label { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--slate); font-weight: 600; }
.kpi .k-value { font-size: 2.1rem; font-weight: 800; margin-top: 0.15rem; line-height: 1.1; }
.kpi .k-sub { font-size: 0.8rem; color: var(--slate); margin-top: 0.2rem; }
.c-violet { color: var(--violet); } .c-green { color: var(--green); } .c-red { color: var(--red); }
.c-amber { color: var(--amber); } .c-cyan { color: var(--cyan); }

/* Chips */
.chip { display: inline-flex; align-items: center; gap: .35rem; padding: .22rem .75rem; border-radius: 999px;
    font-size: .78rem; font-weight: 700; letter-spacing: .02em; border: 1px solid transparent; }
.chip-positive, .chip-clean { background: rgba(52,211,153,.14); color: var(--green); border-color: rgba(52,211,153,.4); }
.chip-negative, .chip-likely { background: rgba(248,113,113,.14); color: var(--red); border-color: rgba(248,113,113,.4); }
.chip-neutral { background: rgba(148,163,184,.14); color: var(--slate); border-color: rgba(148,163,184,.4); }
.chip-suspicious { background: rgba(251,191,36,.14); color: var(--amber); border-color: rgba(251,191,36,.4); }

/* Pills for rules / flags */
.pill { display: inline-block; margin: .15rem .25rem .15rem 0; padding: .12rem .55rem; border-radius: 8px;
    font-size: .74rem; color: #cbd5e1; background: rgba(148,163,184,.12); border: 1px solid rgba(148,163,184,.22); }
.pill-rule { color: #ddd6fe; background: rgba(167,139,250,.12); border-color: rgba(167,139,250,.3); }
.pill-hit { font-family: 'JetBrains Mono', monospace; color: #a5f3fc; background: rgba(34,211,238,.1); border-color: rgba(34,211,238,.3); }

/* Highlighted sentence */
.sentence { font-size: 1.08rem; line-height: 1.75; color: #f1f5f9; margin-bottom: .6rem; }
.hl-pos { background: rgba(52,211,153,.22); color: #bbf7d0; border-radius: 6px; padding: 0 .3rem; font-weight: 600; }
.hl-neg { background: rgba(248,113,113,.22); color: #fecaca; border-radius: 6px; padding: 0 .3rem; font-weight: 600; }
.hl-flip { background: rgba(251,191,36,.22); color: #fde68a; border-radius: 6px; padding: 0 .3rem; font-style: italic; }

/* Score bar (-1 .. +1) */
.scorebar { position: relative; height: 10px; border-radius: 999px; margin: .7rem 0 .3rem 0;
    background: linear-gradient(90deg, #f87171, #94a3b8 50%, #34d399); opacity: .9; }
.scorebar .dot { position: absolute; top: 50%; width: 18px; height: 18px; border-radius: 50%;
    transform: translate(-50%, -50%); background: #fff;
    box-shadow: 0 0 0 4px rgba(255,255,255,.15), 0 0 18px rgba(255,255,255,.6); }
.scorebar-ends { display: flex; justify-content: space-between; font-size: .68rem; color: var(--slate); }

/* Risk meter (scam score) */
.risk { position: relative; height: 10px; border-radius: 999px; background: rgba(148,163,184,.18); margin: .6rem 0 .3rem 0; overflow: hidden; }
.risk .fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #34d399, #fbbf24, #f87171); }

/* Distribution bar */
.dist { display: flex; height: 14px; border-radius: 999px; overflow: hidden; background: rgba(148,163,184,.15); margin-top: .6rem; }
.dist div { height: 100%; }
.legend { display: flex; gap: 1.2rem; font-size: .8rem; color: var(--slate); margin-top: .5rem; flex-wrap: wrap; }
.dot-legend { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: .35rem; }

/* Section headings */
.section { display: flex; align-items: center; gap: .6rem; margin: 1.6rem 0 .8rem 0; font-size: 1.15rem; font-weight: 700; color: #f8fafc; }
.section::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(167,139,250,.5), transparent); }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: .4rem; background: rgba(15,23,42,.6); padding: .35rem; border-radius: 14px; border: 1px solid var(--glass-border); width: fit-content; }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: .45rem 1.1rem; font-weight: 600; color: var(--slate); height: auto; }
.stTabs [aria-selected="true"] { background: linear-gradient(120deg, rgba(124,58,237,.6), rgba(34,211,238,.35)); color: #fff !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* Inputs & buttons */
.stTextArea textarea { background: rgba(15,23,42,.7) !important; border: 1px solid var(--glass-border) !important; border-radius: 14px !important; font-size: .98rem; }
.stTextArea textarea:focus { border-color: var(--violet) !important; box-shadow: 0 0 0 3px rgba(167,139,250,.2) !important; }
[data-testid="stFileUploader"] section { background: rgba(15,23,42,.6); border: 1px dashed rgba(167,139,250,.45); border-radius: 14px; }
.stButton > button[kind="primary"] {
    background: linear-gradient(120deg, #7c3aed, #0891b2); border: 0; border-radius: 12px; font-weight: 700;
    padding: .7rem 1rem; box-shadow: 0 10px 30px -10px rgba(124,58,237,.7); transition: transform .15s, box-shadow .15s;
}
.stButton > button[kind="primary"]:hover { transform: translateY(-1px); box-shadow: 0 14px 34px -12px rgba(124,58,237,.9); }
.stDownloadButton > button { border-radius: 12px; border: 1px solid var(--glass-border); background: var(--glass); }

/* Sidebar */
section[data-testid="stSidebar"] { background: rgba(10,15,30,.85); border-right: 1px solid var(--glass-border); }
.step-card { display: flex; gap: .75rem; margin-bottom: .75rem; }
.step-num { flex: 0 0 28px; height: 28px; border-radius: 9px; display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: .85rem; color: #fff; background: linear-gradient(135deg, var(--violet), var(--cyan)); }
.step-text { font-size: .9rem; color: #cbd5e1; line-height: 1.5; }
.step-text b { color: #f8fafc; }

.empty { text-align: center; padding: 2.2rem 1rem; color: var(--slate); border: 1px dashed var(--glass-border); border-radius: 18px; }
.empty .icon { font-size: 2rem; }
</style>
"""

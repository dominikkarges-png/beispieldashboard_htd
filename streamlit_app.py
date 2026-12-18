"""Planungscockpit Demo: Produktionsnetzwerk, Bedarfsplanung, Bestandsplanung (Beispiel AG, frei erfundene Daten)."""
import base64
import hmac
import time
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from cockpit import build_html

APP_DIR = Path(__file__).parent
st.set_page_config(page_title="Planungscockpit | Dr. Wieselhuber & Partner", layout="wide", initial_sidebar_state="expanded")

NAVY, MID, LIGHT, PALE, GREY, LGREY = "#000055", "#6688BB", "#BBCCEE", "#E4E4F6", "#999999", "#D2D2D2"
GOOD, BAD, AMBER = "#2E7D5B", "#B4553C", "#E8A33D"
SCALE = [[0, PALE], [0.35, LIGHT], [0.7, MID], [1, NAVY]]
DIVERGE = [[0, "#B4553C"], [0.25, "#E3A592"], [0.5, "#F4F5F9"], [0.75, "#8CC2A6"], [1, "#2E7D5B"]]
CFG = {"displayModeBar": False}
FONT = "Inter, Segoe UI, Calibri, sans-serif"
MONATE = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp, .stApp *:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded) {{ font-family: {FONT}; }}
.stApp {{ background:#FAFBFD; }}
header[data-testid="stHeader"], [data-testid="stToolbar"], footer, [data-testid="stDecoration"] {{ display:none !important; }}
.block-container {{ padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1560px; }}
section[data-testid="stSidebar"] {{ background:#fff; border-right:1px solid #E6E8F0; }}
section[data-testid="stSidebar"] .block-container {{ padding-top: 1.2rem; }}
[data-testid="stVerticalBlockBorderWrapper"] > div[style*="border"] , div[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius:14px; }}
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"]) {{ background:#fff; }}
.app-title {{ font-size:1.6rem; font-weight:700; color:{NAVY}; margin:0; letter-spacing:-.01em; }}
.app-sub {{ color:#6B7085; font-size:.93rem; margin-top:3px; }}
.pill {{ display:inline-block; padding:3px 10px; border-radius:999px; font-size:.74rem; font-weight:600; background:{PALE}; color:{NAVY}; }}
.kpi {{ background:#fff; border:1px solid #E6E8F0; border-radius:14px; padding:15px 18px 14px; position:relative; overflow:hidden; }}
.kpi:before {{ content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:{NAVY}; }}
.kpi .l {{ color:#6B7085; font-size:.74rem; text-transform:uppercase; letter-spacing:.05em; font-weight:600; }}
.kpi .v {{ color:{NAVY}; font-size:1.65rem; font-weight:700; margin-top:5px; letter-spacing:-.01em; }}
.kpi .d {{ font-size:.8rem; margin-top:2px; }}
.ct {{ font-weight:700; color:{NAVY}; font-size:1rem; margin:2px 0 2px 0; }}
.cs {{ color:#6B7085; font-size:.8rem; margin:0 0 6px 0; }}
.sec {{ display:flex; align-items:center; gap:10px; margin:26px 0 12px 0; }}
.sec .n {{ width:26px; height:26px; border-radius:8px; background:{NAVY}; color:#fff; font-size:.8rem; font-weight:700;
          display:flex; align-items:center; justify-content:center; }}
.sec .t {{ font-weight:700; color:{NAVY}; font-size:1.08rem; }}
.sec .s {{ color:#6B7085; font-size:.85rem; }}
.brand {{ font-weight:700; color:{NAVY}; font-size:1.12rem; }}
.side-l {{ color:#6B7085; font-size:.72rem; text-transform:uppercase; letter-spacing:.06em; margin:18px 0 6px 0; font-weight:600; }}
.hint {{ color:#6B7085; font-size:.8rem; line-height:1.45; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{ padding:7px 10px; border-radius:9px; margin-bottom:3px; width:100%; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{ background:{PALE}; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {{ font-weight:600; color:{NAVY}; }}
</style>
""", unsafe_allow_html=True)

LOGO_PATH = APP_DIR / "logo.png"
LOGO = base64.b64encode(LOGO_PATH.read_bytes()).decode() if LOGO_PATH.exists() else None


# ---------------- Login (Benutzer und Passwörter in den Streamlit Secrets unter [passwords]) ----------------
def login():
    if st.session_state.get("angemeldet"):
        return
    try:
        nutzer = dict(st.secrets["passwords"])
    except Exception:
        nutzer = {}
    st.markdown("<style>section[data-testid='stSidebar']{display:none;}</style>", unsafe_allow_html=True)
    _, mitte, _ = st.columns([1, 1.1, 1])
    with mitte:
        st.write(""); st.write(""); st.write("")
        with st.container(border=True):
            if LOGO:
                st.markdown(f'<div style="text-align:center;margin:10px 0 18px"><img src="data:image/png;base64,{LOGO}" '
                            'style="height:60px" alt="Dr. Wieselhuber &amp; Partner"></div>', unsafe_allow_html=True)
            st.markdown('<p class="app-title" style="text-align:center;font-size:1.35rem">Planungscockpit</p>'
                        '<div class="app-sub" style="text-align:center;margin-bottom:14px">Bitte melden Sie sich an</div>',
                        unsafe_allow_html=True)
            if not nutzer:
                st.error("Es sind keine Zugangsdaten hinterlegt. Bitte in den Streamlit Secrets einen Abschnitt [passwords] anlegen.")
                st.stop()
            with st.form("login"):
                user = st.text_input("Benutzername")
                pw = st.text_input("Passwort", type="password")
                ok = st.form_submit_button("Anmelden", type="primary", use_container_width=True)
            if ok:
                soll = nutzer.get(user.strip())
                if soll is not None and hmac.compare_digest(pw.encode(), str(soll).encode()):
                    st.session_state["angemeldet"] = True
                    st.session_state["nutzer"] = user.strip()
                    st.rerun()
                time.sleep(1)
                st.error("Benutzername oder Passwort ist falsch.")
    st.stop()


login()


# ---------------- Helfer ----------------
def de(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def header(title, sub):
    c1, c2 = st.columns([4, 1.1])
    c1.markdown(f'<p class="app-title">{title}</p><div class="app-sub">{sub}</div>'
                '<div style="margin-top:9px"><span class="pill">Demo mit frei erfundenen Daten</span></div>', unsafe_allow_html=True)
    if LOGO:
        c2.markdown(f'<div style="text-align:right;padding-top:2px"><img src="data:image/png;base64,{LOGO}" '
                    'style="height:52px;width:auto" alt="Dr. Wieselhuber &amp; Partner"></div>', unsafe_allow_html=True)
    st.write("")


def kpi(col, label, value, delta, tone="good"):
    color = {"good": GOOD, "bad": BAD, "neutral": "#6B7085"}[tone]
    col.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{value}</div>'
                 f'<div class="d" style="color:{color}">{delta}</div></div>', unsafe_allow_html=True)


def ctitle(t, sub=None):
    st.markdown(f'<div class="ct">{t}</div>' + (f'<div class="cs">{sub}</div>' if sub else ""), unsafe_allow_html=True)


def section(n, t, s):
    st.markdown(f'<div class="sec"><div class="n">{n}</div><div><div class="t">{t}</div><div class="s">{s}</div></div></div>',
                unsafe_allow_html=True)


def monatlich(w):
    """Wochenwerte (Montag) tagesgenau auf Kalendermonate verteilen, nur vollständige Monate."""
    idx = pd.date_range(w.index[0], w.index[-1] + pd.Timedelta(days=6), freq="D")
    d = (w / 7).reindex(idx, method="ffill")
    m = d.resample("MS").sum()
    full = d.resample("MS").count() == m.index.days_in_month
    return m[full]


def style(fig, h=340, legend=True):
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=8, b=8), plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(family=FONT, color=NAVY, size=12), showlegend=legend, hoverlabel=dict(font_family=FONT),
                      legend=dict(orientation="h", y=1.1, x=0, bgcolor="rgba(0,0,0,0)"), separators=",.")
    fig.update_xaxes(showgrid=False, linecolor=LGREY)
    fig.update_yaxes(gridcolor="#EEF0F5", zeroline=False)
    return fig


# ---------------- Daten ----------------
@st.cache_data(show_spinner=False)
def netzwerk():
    return pd.read_excel(APP_DIR / "opex_input.xlsx", sheet_name=None)


@st.cache_data(show_spinner=False)
def cockpit_html(height):
    D = netzwerk()
    per = sorted(D["Belastung"]["periode"].astype(str).unique())[-1]
    return build_html(D, per, height, "produktion")


@st.cache_data(show_spinner=False)
def nachfrage():
    rng = np.random.default_rng(11)
    laender = {  # ISO: (Name, Größe, Wachstum p. a.)
        "DEU": ("Deutschland", 1.00, 0.02), "FRA": ("Frankreich", 0.62, -0.04), "ITA": ("Italien", 0.48, 0.05),
        "POL": ("Polen", 0.41, 0.11), "ESP": ("Spanien", 0.36, 0.07), "NLD": ("Niederlande", 0.27, 0.01),
        "GBR": ("Großbritannien", 0.33, -0.07), "AUT": ("Österreich", 0.21, 0.03), "CZE": ("Tschechien", 0.19, 0.09),
        "SWE": ("Schweden", 0.16, -0.03), "BEL": ("Belgien", 0.15, -0.01), "CHE": ("Schweiz", 0.13, 0.04),
        "ROU": ("Rumänien", 0.11, 0.13), "HUN": ("Ungarn", 0.09, 0.06), "DNK": ("Dänemark", 0.08, -0.05)}
    n_h, n_f = 208, 27
    hist_w = pd.date_range("2023-01-02", periods=n_h, freq="W-MON")
    fc_w = pd.date_range(hist_w[-1] + pd.Timedelta(weeks=1), periods=n_f, freq="W-MON")
    rows = {}
    for iso, (name, s, g) in laender.items():
        phase = rng.uniform(-3, 3)
        base = lambda t: 600 * s * (1 + 0.18 * np.sin(2 * np.pi * (t - 8 + phase) / 52)) * (1 + g) ** (t / 52)
        rows[iso] = dict(name=name, hist=base(np.arange(n_h)) * rng.normal(1, 0.07, n_h), fc=base(np.arange(n_h, n_h + n_f)))
    return hist_w, fc_w, rows


@st.cache_data(show_spinner=False)
def materialien():
    rng = np.random.default_rng(5)
    n = 60
    preis = np.round(rng.lognormal(3.2, 0.7, n), 2)
    jahresbedarf = np.round(rng.lognormal(9.3, 0.9, n), -2)
    cv = np.clip(rng.gamma(2.2, 0.13, n), 0.05, 1.2)
    ruest = np.round(rng.uniform(250, 1400, n), -1)
    eoq = np.sqrt(2 * jahresbedarf * ruest / (0.2 * preis))
    los_ist = np.round(eoq * rng.uniform(0.8, 1.9, n) * 0.6, -1)
    sicherheit = np.round(jahresbedarf / 250 * rng.uniform(8, 20, n), -1)
    ueber = rng.random(n) < 0.2
    bestand = np.round(sicherheit + los_ist / 2 * rng.uniform(0.7, 1.3, n) + ueber * jahresbedarf * rng.uniform(0.12, 0.35, n), -1)
    df = pd.DataFrame({"Material": [f"MAT-{2000 + i}" for i in range(n)], "Preis": preis, "Bedarf": jahresbedarf,
                       "CV": cv, "Ruest": ruest, "LosIst": los_ist, "SB": sicherheit, "Bestand": bestand})
    df["Wert"] = df["Bestand"] * df["Preis"]
    df["Verbrauchswert"] = df["Bedarf"] * df["Preis"]
    df = df.sort_values("Verbrauchswert", ascending=False).reset_index(drop=True)
    cum = df["Verbrauchswert"].cumsum() / df["Verbrauchswert"].sum()
    df["ABC"] = np.where(cum <= 0.8, "A", np.where(cum <= 0.95, "B", "C"))
    df["XYZ"] = np.where(df["CV"] <= 0.25, "X", np.where(df["CV"] <= 0.5, "Y", "Z"))
    df["RW"] = df["Bestand"] / (df["Bedarf"] / 250)
    return df


# ---------------- Navigation ----------------
PAGES = {"footprint": "Produktionsnetzwerk", "bedarf": "Bedarfsplanung", "bestand": "Bestandsplanung"}
start = st.query_params.get("view", "footprint")
with st.sidebar:
    st.markdown('<div class="brand">Planungscockpit</div><div class="app-sub">Beispiel AG</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-l">Oberfläche</div>', unsafe_allow_html=True)
    page = st.radio("Oberfläche", list(PAGES.values()), index=list(PAGES).index(start) if start in PAGES else 0,
                    label_visibility="collapsed")
    st.markdown(f'<div class="side-l">Angemeldet</div><div class="hint">{st.session_state.get("nutzer", "")}</div>',
                unsafe_allow_html=True)
    if st.button("Abmelden", use_container_width=True):
        st.session_state.clear()
        st.rerun()


def sidebar_hint():
    with st.sidebar:
        st.markdown('<div class="side-l">Hinweis</div><div class="hint">Werke, Länder, Materialien und alle Zahlen sind frei erfunden. '
                    'Die App zeigt, wie Analysen aus Python als interaktive Weboberfläche nutzbar werden.</div>',
                    unsafe_allow_html=True)


# =====================================================================
# 1  Produktionsnetzwerk
# =====================================================================
if page == PAGES["footprint"]:
    D = netzwerk()
    header("Produktionsnetzwerk", "Werke, Warenströme und Auslastung. Werk anklicken: Kennzahlen und Zoom, zweiter Klick: Werkslayout")
    sto, bel, anl, oee, bst = D["Standorte"], D["Belastung"].copy(), D["Anlagen"], D["OEE"].copy(), D["Bestaende"].copy()
    for d in (bel, oee, bst):
        d["periode"] = d["periode"].astype(str)
    pers = sorted(bel.periode.unique())
    p, p0 = pers[-1], pers[-2]

    def kenn(per):
        b = bel[bel.periode == per].groupby("anlage_id").bedarf_h.sum()
        a = anl.set_index("anlage_id").kapa_h_quartal
        u = b / a.loc[b.index]
        o = oee[oee.periode == per]
        s = bst[(bst.periode == per) & bst.standort_id.isin(sto[sto.typ == "Werk"].standort_id)]
        return dict(u=b.sum() / a.loc[b.index].sum(), eng=int((u >= .95).sum()),
                    oee=(o.verfuegbarkeit * o.leistung * o.qualitaet).mean(),
                    best=(s.rohware_teur + s.halbware_teur + s.fertigware_teur).sum() / 1000)
    k1, k0 = kenn(p), kenn(p0)
    werke = sto[sto.typ == "Werk"]
    k = st.columns(4)
    kpi(k[0], "Netzwerk", f"{len(werke)} Werke", f"{int((sto.typ == 'Vertrieb').sum())} Vertriebsgesellschaften, {de(werke.mitarbeiter.sum())} MA", "neutral")
    kpi(k[1], "Auslastung Netzwerk", f"{de(k1['u']*100)} %", f"{k1['eng']} Engpassanlagen ab 95 %", "bad" if k1["eng"] else "good")
    kpi(k[2], "OEE Ø", f"{de(k1['oee']*100, 1)} %", f"{de((k1['oee']-k0['oee'])*100, 1)} Pp. zum Vorquartal", "good" if k1["oee"] >= k0["oee"] else "bad")
    kpi(k[3], "Bestand Werke", f"{de(k1['best'], 1)} Mio. EUR", f"{de((k1['best']/k0['best']-1)*100, 1)} % zum Vorquartal",
        "good" if k1["best"] <= k0["best"] else "bad")
    st.write("")
    components.html(cockpit_html(760), height=764, scrolling=False)
    st.markdown('<div class="hint" style="margin-top:6px">Bedienung: Werk anklicken zoomt hinein und zeigt Kennzahlen sowie Warenströme. '
                'Zweiter Klick öffnet das Werkslayout mit Anlagen und Engpässen. Zeitachse unten spielt die Quartale ab, '
                'Escape oder die Navigation oben links führt zurück.</div>', unsafe_allow_html=True)
    sidebar_hint()


# =====================================================================
# 2  Bedarfsplanung
# =====================================================================
elif page == PAGES["bedarf"]:
    hist_w, fc_w, rows = nachfrage()
    names = {i: r["name"] for i, r in rows.items()}
    fc6 = {i: r["fc"][:26].sum() for i, r in rows.items()}
    vj = {i: r["hist"][-52:-26].sum() for i, r in rows.items()}       # gleiche Wochen im Vorjahr
    chg = {i: fc6[i] / vj[i] - 1 for i in rows}
    tot, tot_vj = sum(fc6.values()), sum(vj.values())
    header("Bedarfsplanung", "Statistische Prognose je Land auf Wochenbasis, 6 Monate Horizont, Planung mit Freigabe")

    with st.sidebar:
        st.markdown('<div class="side-l">Filter</div>', unsafe_allow_html=True)
        land = st.selectbox("Land", ["Alle Länder"] + [names[i] for i in sorted(fc6, key=fc6.get, reverse=True)])
    sidebar_hint()

    wachs = sorted(chg, key=chg.get)
    k = st.columns(4)
    kpi(k[0], "Prognose 6 Monate", f"{de(tot/1000, 1)} Tsd. t", f"{'+' if tot > tot_vj else ''}{de((tot/tot_vj-1)*100, 1)} % zum Vorjahreszeitraum",
        "good" if tot >= tot_vj else "bad")
    kpi(k[1], "Stärkstes Wachstum", names[wachs[-1]], f"+{de(chg[wachs[-1]]*100, 1)} % zum Vorjahr")
    kpi(k[2], "Stärkster Rückgang", names[wachs[0]], f"{de(chg[wachs[0]]*100, 1)} % zum Vorjahr", "bad")
    kpi(k[3], "Offene Freigaben", "2 von 5", "Marktbereiche, Planungszyklus Januar", "bad")
    st.write("")

    c1, c2 = st.columns([1.05, 1.45])
    with c1.container(border=True):
        ctitle("Prognose je Land", "Nächste 6 Monate, Hover für Details")
        modus = st.segmented_control("Kennzahl", ["Volumen", "Veränderung zum Vorjahr"], default="Veränderung zum Vorjahr",
                                     label_visibility="collapsed")
        isos = list(rows)
        if modus == "Volumen":
            z, cs, zmid, title, fmt = [fc6[i] for i in isos], SCALE, None, "t", "%{z:,.0f} t"
        else:
            z, cs, zmid, title, fmt = [chg[i] * 100 for i in isos], DIVERGE, 0, "%", "%{z:+.1f} %"
        fig = go.Figure(go.Choropleth(
            locations=isos, z=z, locationmode="ISO-3", colorscale=cs, zmid=zmid,
            zmin=-15 if zmid == 0 else None, zmax=15 if zmid == 0 else None,
            text=[names[i] for i in isos], marker_line_color="white", marker_line_width=.9,
            customdata=np.stack([[fc6[i] for i in isos], [chg[i] * 100 for i in isos]], axis=1),
            colorbar=dict(thickness=10, len=.55, title=dict(text=title, side="right"), x=.98),
            hovertemplate="<b>%{text}</b><br>Prognose %{customdata[0]:,.0f} t<br>Vorjahr %{customdata[1]:+.1f} %<extra></extra>"))
        if land != "Alle Länder":
            fig.add_trace(go.Choropleth(locations=[i for i in isos if names[i] == land], z=[1], locationmode="ISO-3", showscale=False,
                                        colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                                        marker_line_color=NAVY, marker_line_width=3, hoverinfo="skip"))
        fig.update_geos(scope="europe", projection_type="mercator", lataxis_range=[36, 66], lonaxis_range=[-11, 30],
                        showland=True, landcolor="#F1F2F7", showcountries=True, countrycolor="white", showframe=False,
                        showcoastlines=False, bgcolor="white")
        fig.update_layout(height=436, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="white", font=dict(family=FONT, color=NAVY),
                          separators=",.")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "scrollZoom": True})

    with c2.container(border=True):
        a, b = st.columns([1.6, 1])
        with a:
            ctitle(f"Absatz, Prognose und Plan: {land}", "Zeitraum über die Buttons oder den Regler unten wählen")
        agg = b.segmented_control("Raster", ["Woche", "Monat"], default="Woche", label_visibility="collapsed")
        sel = list(rows) if land == "Alle Länder" else [i for i in rows if names[i] == land]
        h = pd.Series(sum(rows[i]["hist"] for i in sel), index=hist_w)
        f = pd.Series(sum(rows[i]["fc"] for i in sel), index=fc_w)
        if agg == "Monat":
            h, f = monatlich(h), monatlich(f)
        unit = "t je Woche" if agg == "Woche" else "t je Monat"
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(f.index) + list(f.index[::-1]), y=list(f.values * 1.08) + list((f.values * .92)[::-1]),
                                 fill="toself", fillcolor="rgba(187,204,238,.45)", line=dict(width=0), name="Prognoseband", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=h.index, y=h.values, name="Ist", line=dict(color=NAVY, width=1.8),
                                 hovertemplate="%{x|%d.%m.%Y}<br>Ist %{y:,.0f} t<extra></extra>"))
        fig.add_trace(go.Scatter(x=f.index, y=f.values, name="Prognose", line=dict(color=MID, width=2.5, dash="dot"),
                                 hovertemplate="%{x|%d.%m.%Y}<br>Prognose %{y:,.0f} t<extra></extra>"))
        fig.add_trace(go.Scatter(x=f.index, y=f.values * 1.02, name="Plan", line=dict(color=NAVY, width=2.5),
                                 hovertemplate="%{x|%d.%m.%Y}<br>Plan %{y:,.0f} t<extra></extra>"))
        fig.add_vline(x=fc_w[0], line=dict(color=LGREY, width=1, dash="dash"))
        end = fc_w[-1] + pd.Timedelta(days=7)
        fig.update_xaxes(range=[end - pd.DateOffset(years=2), end], tickformat="%m.%Y",
                         rangeselector=dict(buttons=[dict(count=1, label="1 Jahr", step="year", stepmode="backward"),
                                                     dict(count=2, label="2 Jahre", step="year", stepmode="backward"),
                                                     dict(step="all", label="Alles")],
                                            bgcolor="#F1F2F7", activecolor=LIGHT, font=dict(color=NAVY, size=11), x=0, y=1.13),
                         rangeslider=dict(visible=True, thickness=.07, bgcolor="#F6F7FB", bordercolor=LGREY))
        fig.update_yaxes(title_text=unit)
        style(fig, 470)
        fig.update_layout(legend=dict(y=1.13, x=.36), margin=dict(t=34))
        st.plotly_chart(fig, use_container_width=True, config=CFG)

    st.write("")
    mb = {"Industrie": .34, "Bau": .25, "Automotive": .19, "Verpackung": .14, "Agrar": .08}
    ftot = pd.Series(sum(r["fc"] for r in rows.values()), index=fc_w)
    monat = monatlich(ftot).iloc[:6]
    mon_lab = [f"{MONATE[d.month-1]} {str(d.year)[2:]}" for d in monat.index]
    adj = {"Industrie": [0, 0, 150, 200, 0, 0], "Bau": [0, -100, 0, 0, 120, 0], "Automotive": [-200, -150, 0, 0, 0, 0],
           "Verpackung": [0] * 6, "Agrar": [0, 0, 0, 180, 220, 0]}
    status = {"Industrie": "Freigegeben", "Bau": "Freigegeben", "Automotive": "In Prüfung", "Verpackung": "Freigegeben", "Agrar": "In Bearbeitung"}
    komm = {"Industrie": "Neukunde ab März", "Bau": "Projektverschiebung", "Automotive": "Werksferien Kunde", "Agrar": "Saisonstart früher"}
    tab = []
    for m, s in mb.items():
        prog = np.round(monat.values * s / 10) * 10
        plan = prog + np.array(adj[m])
        tab.append({"Marktbereich": m, **{lab: int(v) for lab, v in zip(mon_lab, plan)},
                    "Abw. zur Prognose": f"{(plan.sum()-prog.sum())/prog.sum()*100:+.1f} %".replace(".", ","),
                    "Status": status[m], "Kommentar": komm.get(m, "")})
    with st.container(border=True):
        ctitle("Plan je Marktbereich und Monat (t)", "Zellen direkt editierbar, Status und Kommentar je Marktbereich")
        st.data_editor(pd.DataFrame(tab), hide_index=True, use_container_width=True,
                       column_config={"Abw. zur Prognose": st.column_config.TextColumn(disabled=True),
                                      "Status": st.column_config.SelectboxColumn(options=["In Bearbeitung", "In Prüfung", "Freigegeben"]),
                                      **{lab: st.column_config.NumberColumn(format="%d") for lab in mon_lab}})
        b1, b2, b3, _ = st.columns([1, 1, 1.3, 3])
        if b1.button("Freigeben", type="primary", use_container_width=True):
            st.toast("Plan freigegeben (Demo, es wird nichts gespeichert)")
        b2.button("Zurückgeben", use_container_width=True)
        b3.download_button("Plan exportieren (CSV)", pd.DataFrame(tab).to_csv(index=False, sep=";").encode("utf-8-sig"),
                           "plan_demo.csv", use_container_width=True)


# =====================================================================
# 3  Bestandsplanung
# =====================================================================
else:
    header("Bestandsplanung", "Lagerreichweite im Netzwerk und Hebel zur Bestandsreduktion auf Materialebene")
    with st.sidebar:
        st.markdown('<div class="side-l">Netzwerk</div>', unsafe_allow_html=True)
        ziel_lrw = st.slider("Ziel Lagerreichweite Werke (Tage)", 40, 120, 70, step=5)
        st.markdown('<div class="side-l">Materialebene</div>', unsafe_allow_html=True)
        zins = st.slider("Lagerhaltungskostensatz p. a. (%)", 10, 35, 20)
        ziel_rw = st.slider("Ziel Reichweite Material (Arbeitstage)", 20, 90, 60, step=5)
        ruest_f = st.slider("Rüstkosten (Faktor)", 0.5, 2.0, 1.0, step=0.1)
    sidebar_hint()

    # ---------- 1 Lagerreichweite im Netzwerk
    D = netzwerk()
    sto, bst = D["Standorte"], D["Bestaende"].copy()
    bst["periode"] = bst["periode"].astype(str)
    bst = bst.merge(sto[["standort_id", "stadt", "typ"]], on="standort_id")
    wk = bst[bst.typ == "Werk"].copy()
    wk["tag"] = wk.herstellkosten_quartal_teur / 90
    for c in ("rohware", "halbware", "fertigware"):
        wk[f"rw_{c}"] = wk[f"{c}_teur"] / wk["tag"]
    wk["best"] = wk.rohware_teur + wk.halbware_teur + wk.fertigware_teur
    wk["rw"] = wk.best / wk.tag
    pers = sorted(wk.periode.unique())
    cur, prev = wk[wk.periode == pers[-1]], wk[wk.periode == pers[-2]]
    rw_now, rw_prev = cur.best.sum() / cur.tag.sum(), prev.best.sum() / prev.tag.sum()
    ueber = (np.maximum(cur.rw - ziel_lrw, 0) * cur.tag).sum()

    section(1, "Lagerreichweite im Netzwerk", f"Reichweite = Bestand / Herstellkosten je Tag, Stand {pers[-1][5:]}/{pers[-1][:4]}")
    k = st.columns(4)
    kpi(k[0], "Bestand Werke", f"{de(cur.best.sum()/1000, 1)} Mio. EUR", f"{de((cur.best.sum()/prev.best.sum()-1)*100, 1)} % zum Vorquartal",
        "good" if cur.best.sum() <= prev.best.sum() else "bad")
    kpi(k[1], "Lagerreichweite Ø", f"{de(rw_now)} Tage", f"Ziel {ziel_lrw} Tage, Vorquartal {de(rw_prev)} Tage", "good" if rw_now <= ziel_lrw else "bad")
    top = cur.sort_values("rw").iloc[-1]
    kpi(k[2], "Höchste Reichweite", f"{top.stadt}", f"{de(top.rw)} Tage", "bad" if top.rw > ziel_lrw else "good")
    kpi(k[3], "Bestand über Ziel", f"{de(ueber/1000, 1)} Mio. EUR", "Abbaupotenzial bei Zielreichweite", "neutral")
    st.write("")
    c1, c2 = st.columns([1.15, 1])
    with c1.container(border=True):
        ctitle("Lagerreichweite je Werk nach Bestandsart (Tage)", "Gestrichelt: Zielreichweite aus der Seitenleiste")
        cs = cur.sort_values("rw")
        fig = go.Figure()
        for c, lab, col in (("rohware", "Rohware", NAVY), ("halbware", "Halbware", MID), ("fertigware", "Fertigware", LIGHT)):
            fig.add_trace(go.Bar(y=cs.stadt, x=cs[f"rw_{c}"], name=lab, orientation="h", marker_color=col,
                                 hovertemplate=f"%{{y}}<br>{lab}: %{{x:.0f}} Tage<extra></extra>"))
        fig.add_trace(go.Scatter(y=cs.stadt, x=cs.rw, mode="text", text=[f"  {de(v)} Tage" for v in cs.rw], textposition="middle right",
                                 showlegend=False, hoverinfo="skip", textfont=dict(color=NAVY, size=12)))
        fig.add_vline(x=ziel_lrw, line=dict(color=BAD, width=2, dash="dash"))
        fig.update_layout(barmode="stack", bargap=.35, legend=dict(traceorder="normal"))
        fig.update_xaxes(range=[0, max(cs.rw.max(), ziel_lrw) * 1.18])
        st.plotly_chart(style(fig, 330), use_container_width=True, config=CFG)
    with c2.container(border=True):
        ctitle("Entwicklung Lagerreichweite je Werk (Tage)", "Quartalswerte, Klick in die Legende blendet Werke aus")
        fig = go.Figure()
        cols = [NAVY, MID, LIGHT, GREY, AMBER]
        qlab = [f"Q{(int(p[5:]) - 1)//3 + 1} {p[2:4]}" for p in pers]
        for (sid, g), col in zip(wk.groupby("stadt"), cols):
            g = g.sort_values("periode")
            fig.add_trace(go.Scatter(x=qlab, y=g.rw, name=sid, mode="lines+markers", line=dict(color=col, width=2.2),
                                     hovertemplate=f"{sid}<br>%{{x}}: %{{y:.0f}} Tage<extra></extra>"))
        fig.add_hline(y=ziel_lrw, line=dict(color=BAD, width=1.5, dash="dash"))
        st.plotly_chart(style(fig, 330), use_container_width=True, config=CFG)

    # ---------- 2 Materialebene
    df = materialien().copy()
    df["LosOpt"] = np.round(np.sqrt(2 * df["Bedarf"] * df["Ruest"] * ruest_f / (zins / 100 * df["Preis"])), -1)
    df["EffektLos"] = np.maximum(df["LosIst"] - df["LosOpt"], 0) / 2 * df["Preis"]
    df["Ueber"] = np.maximum(df["RW"] - ziel_rw, 0) / df["RW"] * df["Wert"]
    df["Potenzial"] = np.minimum(df["EffektLos"] + df["Ueber"], df["Wert"] - df["SB"] * df["Preis"]).clip(lower=0)
    wert = df["Wert"].sum()
    rw_avg = (df["RW"] * df["Wert"]).sum() / wert
    ueber90 = df.loc[df["RW"] > 90, "Wert"].sum()
    potenzial = df["Potenzial"].sum()

    section(2, "Materialebene Werk Ulm", f"{len(df)} Kaufteile und Halbfabrikate: ABC/XYZ, Reichweite, Losgrößen und Abbaupotenzial")
    k = st.columns(4)
    kpi(k[0], "Bestandswert Auswahl", f"{de(wert/1e6, 2)} Mio. EUR", f"{len(df)} Materialien", "neutral")
    kpi(k[1], "Reichweite Ø (wertgewichtet)", f"{de(rw_avg)} Arbeitstage", f"Ziel {ziel_rw} Tage", "good" if rw_avg <= ziel_rw else "bad")
    kpi(k[2], "Reichweite über 90 Tage", f"{de(ueber90/1e6, 2)} Mio. EUR", f"{de(ueber90/wert*100)} % des Bestandswerts", "bad")
    kpi(k[3], "Reduktionspotenzial", f"{de(potenzial/1e6, 2)} Mio. EUR", f"{de(potenzial/wert*100)} % aus Losgröße und Überreichweite")
    st.write("")

    c1, c2, c3 = st.columns([1, 1, 1.2])
    with c1.container(border=True):
        ctitle("ABC/XYZ Matrix", "Anteil am Bestandswert und Anzahl Materialien")
        z, txt = [], []
        for a in "ABC":
            row, trow = [], []
            for x in "XYZ":
                sub = df[(df.ABC == a) & (df.XYZ == x)]
                v = sub["Wert"].sum() / wert * 100
                row.append(v)
                trow.append(f"<b>{de(v)} %</b><br><span style='font-size:10px'>{len(sub)} Mat.</span>")
            z.append(row); txt.append(trow)
        fig = go.Figure(go.Heatmap(z=z, x=["X", "Y", "Z"], y=["A", "B", "C"], text=txt, texttemplate="%{text}",
                                   textfont=dict(size=14), colorscale=SCALE, showscale=False, xgap=5, ygap=5,
                                   hovertemplate="%{y}%{x}: %{z:.0f} %<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(style(fig, 300, legend=False), use_container_width=True, config=CFG)
    with c2.container(border=True):
        ctitle("Bestandswert nach Reichweite", "Mio. EUR je Reichweitenklasse in Arbeitstagen")
        bins = [0, 30, 60, 90, 180, 1e9]
        lab = ["<30", "30-60", "60-90", "90-180", ">180"]
        g = df.groupby(pd.cut(df["RW"], bins, labels=lab), observed=False)["Wert"].sum() / 1e6
        fig = go.Figure(go.Bar(x=lab, y=g.values, marker_color=[LIGHT, LIGHT, LIGHT, MID, NAVY],
                               text=[de(v, 2) for v in g.values], textposition="outside"))
        fig.update_yaxes(range=[0, g.max() * 1.25])
        st.plotly_chart(style(fig, 300, legend=False), use_container_width=True, config=CFG)
    with c3.container(border=True):
        ctitle("Bestandsentwicklung und Ziel", "Mio. EUR, Ziel = Bestand nach Umsetzung der Hebel")
        mon = pd.date_range("2026-01-01", periods=12, freq="MS")
        verlauf = wert / 1e6 * np.array([1.12, 1.10, 1.13, 1.09, 1.06, 1.08, 1.05, 1.03, 1.04, 1.02, 1.01, 1.0])
        ziel = (wert - potenzial) / 1e6
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=mon, y=verlauf, name="Bestand", line=dict(color=NAVY, width=2.5), mode="lines+markers",
                                 fill="tozeroy", fillcolor="rgba(0,0,85,.05)"))
        fig.add_trace(go.Scatter(x=mon, y=[ziel] * 12, name="Ziel", line=dict(color=GOOD, width=2, dash="dash")))
        fig.update_xaxes(tickvals=mon[::3], ticktext=["Jan 26", "Apr 26", "Jul 26", "Okt 26"])
        fig.update_yaxes(range=[0, max(verlauf) * 1.15])
        st.plotly_chart(style(fig, 300), use_container_width=True, config=CFG)

    st.write("")
    with st.container(border=True):
        ctitle("Hebel je Material", "Sortiert nach Potenzial, Reichweite in Arbeitstagen, Parameter in der Seitenleiste")
        t = df.sort_values("Potenzial", ascending=False).copy()
        t["Klasse"] = t["ABC"] + t["XYZ"]
        t["Bestand T€"] = t["Wert"] / 1000
        t["Potenzial T€"] = t["Potenzial"] / 1000
        show = t[["Material", "Klasse", "Bestand T€", "RW", "LosIst", "LosOpt", "Potenzial T€"]].head(12)
        st.dataframe(show, hide_index=True, use_container_width=True, height=458,
                     column_config={"Bestand T€": st.column_config.NumberColumn(format="%.0f"),
                                    "RW": st.column_config.NumberColumn("Reichweite", format="%.0f"),
                                    "LosIst": st.column_config.NumberColumn("Los Ist (Stk.)", format="%d"),
                                    "LosOpt": st.column_config.NumberColumn("Los optimal (Stk.)", format="%d"),
                                    "Potenzial T€": st.column_config.ProgressColumn(format="%.0f", min_value=0,
                                                                                    max_value=float(show["Potenzial T€"].max()))})
        st.markdown('<div class="hint">Optimale Losgröße nach Andler aus Jahresbedarf, Rüstkosten und Lagerhaltungskostensatz. '
                    'Potenzial = Abbau Zyklusbestand plus Bestand oberhalb der Zielreichweite, begrenzt auf den Sicherheitsbestand.</div>',
                    unsafe_allow_html=True)

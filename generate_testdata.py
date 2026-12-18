"""
Planungscockpit Demo | Testdaten-Generator (Beispiel AG, frei erfunden)
Erzeugt data/opex_input.xlsx im Zielformat des Cockpits.
Alle Zahlen sind FIKTIV und nur für die Demo bestimmt.
Später wird diese Datei durch den ERP/MES-Export ersetzt (gleiche Blätter, gleiche Spalten).
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

random.seed(42)
np.random.seed(42)

OUT = Path(__file__).parent / "opex_input.xlsx"


# Stichtage: quartalsweise Aktualisierung (Snapshot alle 3 Monate)
PERIODEN = ["2025-03", "2025-06", "2025-09", "2025-12", "2026-03", "2026-06", "2026-09", "2026-12"]

# ---------------------------------------------------------------- Standorte
standorte = pd.DataFrame([
    # id, name, typ, land, stadt, lat, lon, ma
    ["ULM", "Beispiel AG Werk Ulm", "Werk", "DE", "Ulm", 48.401, 9.987, 620],
    ["QRO", "Beispiel AG Werk Querétaro", "Werk", "MX", "Querétaro", 20.588, -100.389, 160],
    ["SUZ", "Beispiel AG Werk Suzhou", "Werk", "CN", "Suzhou", 31.299, 120.585, 210],
    ["LYO", "Beispiel AG Werk Lyon", "Werk", "FR", "Lyon", 45.764, 4.836, 70],
    ["BRN", "Beispiel AG Werk Brno", "Werk", "CZ", "Brno", 49.195, 16.608, 120],
    ["VG_DE", "Vertrieb Deutschland", "Vertrieb", "DE", "Stuttgart", 48.776, 9.183, 45],
    ["VG_UK", "Vertrieb Großbritannien", "Vertrieb", "GB", "Birmingham", 52.486, -1.890, 30],
    ["VG_DK", "Vertrieb Dänemark", "Vertrieb", "DK", "Kolding", 55.490, 9.472, 18],
    ["VG_FR", "Vertrieb Frankreich", "Vertrieb", "FR", "Paris", 48.857, 2.352, 25],
    ["VG_ES", "Vertrieb Spanien", "Vertrieb", "ES", "Barcelona", 41.387, 2.170, 15],
    ["VG_PL", "Vertrieb Polen", "Vertrieb", "PL", "Poznań", 52.406, 16.925, 14],
    ["VG_IT", "Vertrieb Italien", "Vertrieb", "IT", "Mailand", 45.464, 9.190, 12],
    ["VG_SE", "Vertrieb Schweden", "Vertrieb", "SE", "Göteborg", 57.709, 11.975, 10],
    ["VG_CZ", "Vertrieb Tschechien", "Vertrieb", "CZ", "Prag", 50.075, 14.438, 12],
    ["VG_NL", "Vertrieb Benelux", "Vertrieb", "NL", "Utrecht", 52.091, 5.122, 11],
    ["VG_ZA", "Vertrieb Südafrika", "Vertrieb", "ZA", "Johannesburg", -26.204, 28.047, 9],
    ["VG_AU", "Vertrieb Australien", "Vertrieb", "AU", "Melbourne", -37.814, 144.963, 8],
    ["VG_JP", "Vertrieb Japan", "Vertrieb", "JP", "Tokio", 35.676, 139.650, 7],
], columns=["standort_id", "name", "typ", "land", "stadt", "lat", "lon", "mitarbeiter"])

WERKE = standorte.loc[standorte.typ == "Werk", "standort_id"].tolist()
VGS = standorte.loc[standorte.typ == "Vertrieb", "standort_id"].tolist()

# ---------------------------------------------------------------- Lieferanten
lieferanten = pd.DataFrame([
    ["L01", "Stahlband Süd", "Stahlband / Blech", "DE", "Augsburg", 48.371, 10.898],
    ["L02", "Kunststoffgranulat Rhein", "PA / PP Granulat", "DE", "Ludwigshafen", 49.477, 8.445],
    ["L03", "PU Systems Grenoble", "PU Rohstoffe", "FR", "Grenoble", 45.188, 5.724],
    ["L04", "Bearing Co. Ningbo", "Kugellager", "CN", "Ningbo", 29.868, 121.544],
    ["L05", "Wälzlager Schweinfurt", "Kugellager", "DE", "Schweinfurt", 50.049, 10.221],
    ["L06", "Stahlguss Ostrava", "Gussteile", "CZ", "Ostrava", 49.820, 18.262],
    ["L07", "Fastener Taicang", "Verbindungselemente", "CN", "Taicang", 31.447, 121.128],
    ["L08", "Acero Monterrey", "Stahlblech", "MX", "Monterrey", 25.686, -100.316],
    ["L09", "Gumárna Zlín", "Gummi / TPE", "CZ", "Zlín", 49.226, 17.667],
    ["L10", "Galvanik Allgäu", "Oberflächen (Lohnfertigung)", "DE", "Kempten", 47.726, 10.315],
    ["L11", "Polymer Shanghai", "PA / PP Granulat", "CN", "Shanghai", 31.230, 121.474],
    ["L12", "Verpackung Oberschwaben", "Verpackung", "DE", "Biberach", 48.098, 9.788],
], columns=["lieferant_id", "name", "warengruppe", "land", "stadt", "lat", "lon"])

# Zuordnung Werk zu Lieferanten (Einkaufsvolumen p.a. in TEUR, Basiswert)
einkauf_basis = {
    "ULM": {"L01": 9800, "L02": 7400, "L05": 4100, "L04": 3200, "L06": 1800, "L10": 2600, "L12": 900, "L07": 1100},
    "QRO": {"L08": 2900, "L04": 1300, "L02": 900},
    "SUZ": {"L11": 3600, "L04": 2400, "L07": 1500},
    "LYO": {"L03": 2700, "L02": 500},
    "BRN": {"L09": 1400, "L08": 1600, "L04": 700},
}

# ---------------------------------------------------------------- Produktfamilien
produktfamilien = pd.DataFrame([
    ["PF_MED", "Präzisionsmodule", "Module mit hohen Qualitätsanforderungen"],
    ["PF_INS", "Standardmodule", "Katalogprogramm, hohe Stückzahlen"],
    ["PF_FUR", "Kunststoffteile", "Spritzgussteile für Montage und Ersatzteile"],
    ["PF_IND", "Industriekomponenten", "Komponenten für Maschinen- und Anlagenbau"],
    ["PF_HD", "Schwerlastkomponenten", "Großteile, Sonderanfertigungen"],
    ["PF_WHL", "Baugruppen", "Vormontierte Baugruppen"],
    ["PF_PU", "PU-Komponenten", "PU-Laufflächen, Bandagen"],
], columns=["pf_id", "produktfamilie", "beschreibung"])

# Komplexitätsmatrix: S = Serienfertigung, Q = qualifiziert (Backup), - = nicht möglich
km = {
    "ULM": {"PF_MED": "S", "PF_INS": "S", "PF_FUR": "S", "PF_IND": "S", "PF_HD": "Q", "PF_WHL": "S", "PF_PU": "-"},
    "QRO": {"PF_MED": "S", "PF_INS": "Q", "PF_FUR": "-", "PF_IND": "S", "PF_HD": "-", "PF_WHL": "Q", "PF_PU": "-"},
    "SUZ": {"PF_MED": "Q", "PF_INS": "S", "PF_FUR": "S", "PF_IND": "S", "PF_HD": "-", "PF_WHL": "S", "PF_PU": "-"},
    "LYO": {"PF_MED": "-", "PF_INS": "-", "PF_FUR": "-", "PF_IND": "-", "PF_HD": "-", "PF_WHL": "Q", "PF_PU": "S"},
    "BRN": {"PF_MED": "Q", "PF_INS": "S", "PF_FUR": "-", "PF_IND": "S", "PF_HD": "S", "PF_WHL": "S", "PF_PU": "-"},
}

# ---------------------------------------------------------------- Hallen und Anlagen (Layout)
# Hallen: Koordinaten in Metern (x, y, breite, tiefe)
hallen_def = {
    # Hallen grenzen direkt aneinander (gemeinsame Wände). Präfix H = Fertigung, L = Lager, B = Büro / Sozial
    "ULM": [
        ["H1", "Halle 1 Spritzguss", 0, 0, 92, 48],
        ["H2", "Halle 2 Stanzerei / Blech", 92, 0, 70, 48],
        ["L1", "Lager Rohware / Halbware", 162, 0, 44, 48],
        ["H3", "Halle 3 Montage Präzision", 0, 48, 92, 44],
        ["H4", "Halle 4 Montage Industrie", 92, 48, 70, 44],
        ["L2", "Lager Fertigware / Versand", 162, 48, 44, 44],
        ["B1", "Verwaltung / Sozialräume", 0, 92, 62, 14],
    ],
    "QRO": [
        ["H1", "Fertigung", 0, 0, 82, 44],
        ["H2", "Montage", 0, 44, 82, 36],
        ["L1", "Lager / Versand", 82, 0, 36, 80],
        ["B1", "Büro", 0, 80, 40, 12],
    ],
    "SUZ": [
        ["H1", "Spritzguss", 0, 0, 74, 40],
        ["H2", "Montage", 0, 40, 74, 38],
        ["L1", "Lager / Versand", 74, 0, 36, 78],
        ["B1", "Büro", 0, 78, 36, 12],
    ],
    "LYO": [
        ["H1", "PU-Gießerei", 0, 0, 60, 42],
        ["L1", "Lager / Versand", 60, 0, 28, 42],
        ["B1", "Büro", 0, 42, 30, 10],
    ],
    "BRN": [
        ["H1", "Blech / Schweißen", 0, 0, 72, 40],
        ["H2", "Montage", 0, 40, 72, 34],
        ["L1", "Lager / Versand", 72, 0, 32, 74],
        ["B1", "Büro", 0, 74, 34, 10],
    ],
}
hallen = pd.DataFrame(
    [[w] + h for w, hs in hallen_def.items() for h in hs],
    columns=["standort_id", "halle_id", "bezeichnung", "x", "y", "breite", "tiefe"],
)

# Technologien je Halle (Typ, Anzahl, Kapa-Stunden je Quartal, PF-Mix)
H_Q = 13 * 5 * 3 * 7.5  # 13 Wochen, 5 Tage, 3 Schichten, 7,5 h ≈ 1.462 h pro Quartal
tech_def = {
    ("ULM", "H1"): [("Spritzguss", "SG", 14, H_Q, ["PF_MED", "PF_INS", "PF_FUR", "PF_WHL"])],
    ("ULM", "H2"): [("Stanzen / Umformen", "ST", 6, H_Q, ["PF_MED", "PF_IND", "PF_INS"]),
                    ("Schweißen", "SW", 3, H_Q * 0.67, ["PF_IND", "PF_HD"])],
    ("ULM", "H3"): [("Montage vollautomatisch", "MV", 4, H_Q, ["PF_MED"]),
                    ("Montage halbautomatisch", "MH", 5, H_Q * 0.67, ["PF_MED", "PF_INS"])],
    ("ULM", "H4"): [("Montage halbautomatisch", "MH", 4, H_Q * 0.67, ["PF_IND", "PF_FUR"]),
                    ("Montage manuell", "MM", 4, H_Q * 0.33, ["PF_IND", "PF_HD"])],
    ("QRO", "H1"): [("Stanzen / Umformen", "ST", 3, H_Q * 0.67, ["PF_IND", "PF_MED"]),
                    ("Spritzguss", "SG", 4, H_Q, ["PF_MED", "PF_IND"])],
    ("QRO", "H2"): [("Montage halbautomatisch", "MH", 4, H_Q * 0.67, ["PF_MED", "PF_IND"])],
    ("SUZ", "H1"): [("Spritzguss", "SG", 8, H_Q, ["PF_INS", "PF_FUR", "PF_WHL"])],
    ("SUZ", "H2"): [("Montage halbautomatisch", "MH", 5, H_Q * 0.67, ["PF_INS", "PF_FUR", "PF_IND"]),
                    ("Montage manuell", "MM", 3, H_Q * 0.67, ["PF_IND"])],
    ("LYO", "H1"): [("PU-Gießen", "PU", 5, H_Q, ["PF_PU", "PF_WHL"])],
    ("BRN", "H1"): [("Stanzen / Umformen", "ST", 2, H_Q * 0.67, ["PF_HD", "PF_IND"]),
                    ("Schweißen", "SW", 3, H_Q * 0.67, ["PF_HD"])],
    ("BRN", "H2"): [("Montage manuell", "MM", 4, H_Q * 0.67, ["PF_HD", "PF_INS", "PF_IND"])],
}

# Realistische Grundflächen je Technologie (Länge entlang Fahrweg, Tiefe quer dazu) in Metern
FUSS = {"SG": (6, 12.5), "ST": (8, 8), "SW": (9, 9), "MV": (18, 6), "MH": (12, 5), "MM": (6.5, 4), "PU": (11, 11)}
anlagen_rows = []
zaehler = {}
for (w, h), techs in tech_def.items():
    hx, hy, hb, ht = hallen.loc[(hallen.standort_id == w) & (hallen.halle_id == h), ["x", "y", "breite", "tiefe"]].iloc[0]
    liste = []
    for tech, kurz, n, kapa, pfs in techs:
        for _ in range(n):
            k = zaehler.get((w, kurz), 0)
            zaehler[(w, kurz)] = k + 1
            liste.append((tech, kurz, k + 1, kapa, pfs))
    # zwei Reihen beidseits eines Hauptfahrwegs (5 m), oben 6 m für Beschriftung
    yb, yt = hy + 3, hy + ht - 6
    yc, gang = (yb + yt) / 2, 5
    reihe_h = (yt - yb - gang) / 2
    halb = int(np.ceil(len(liste) / 2))
    for r_i, reihe in enumerate((liste[:halb], liste[halb:])):
        if not reihe:
            continue
        breiten = [FUSS[x[1]][0] for x in reihe]
        tiefen = [FUSS[x[1]][1] for x in reihe]
        luecke = 2.5
        verf = hb - 6
        s_fak = min(1.0, (verf - luecke * (len(reihe) - 1)) / sum(breiten), reihe_h / max(tiefen))
        frei = verf - s_fak * sum(breiten)
        luecke = frei / max(len(reihe) - 1, 1) if len(reihe) > 1 else 0
        x = hx + 3 + (0 if len(reihe) > 1 else (verf - s_fak * breiten[0]) / 2)
        for (tech, kurz, nr, kapa, pfs), bw, td in zip(reihe, breiten, tiefen):
            bw, td = bw * s_fak, td * s_fak
            y = yc - gang / 2 - td if r_i == 0 else yc + gang / 2
            anlagen_rows.append([
                w, f"{w}-{kurz}{nr:02d}", f"{tech} {nr:02d}", tech, h,
                round(x, 1), round(y, 1), round(bw, 1), round(td, 1), round(kapa), ",".join(pfs),
            ])
            x += bw + luecke
anlagen = pd.DataFrame(anlagen_rows, columns=[
    "standort_id", "anlage_id", "bezeichnung", "technologie", "halle_id",
    "x", "y", "breite", "tiefe", "kapa_h_quartal", "produktfamilien"])

# ---------------------------------------------------------------- Belastung je Anlage, Periode, PF
# Trends: Ulm leicht rückläufig, Suzhou wachsend, Präzision in Ulm Engpass
werk_trend = {"ULM": -0.008, "QRO": 0.005, "SUZ": 0.012, "LYO": 0.0, "BRN": 0.01}
belastung_rows = []
for _, a in anlagen.iterrows():
    base = np.random.uniform(0.66, 0.90)
    engpass = a.anlage_id in ("ULM-MV01", "ULM-MV02", "ULM-SG03", "ULM-SW01", "SUZ-SG02", "QRO-MH02", "LYO-PU01")
    if engpass:
        base = np.random.uniform(0.98, 1.06)  # bewusst gesetzte Engpässe
    pfs = a.produktfamilien.split(",")
    w_pf = np.random.dirichlet(np.ones(len(pfs)) * 2)
    for p_i, per in enumerate(PERIODEN):
        saison = 1 + 0.04 * np.sin(p_i * np.pi / 2)
        trend = 1 + (0.004 if engpass else werk_trend[a.standort_id]) * p_i
        auslast = base * saison * trend * np.random.uniform(0.96, 1.04)
        bedarf = a.kapa_h_quartal * auslast
        for pf, w in zip(pfs, w_pf):
            belastung_rows.append([per, a.standort_id, a.anlage_id, pf, round(bedarf * w, 1)])
belastung = pd.DataFrame(belastung_rows, columns=["periode", "standort_id", "anlage_id", "pf_id", "bedarf_h"])

# Komplexitätsmatrix konsistent zur Belastung: Volumen vorhanden = Serie, sonst Q/- laut Workshop-Einschätzung
mit_volumen = set(zip(belastung.standort_id, belastung.pf_id))
for w in km:
    for pf in km[w]:
        if (w, pf) in mit_volumen:
            km[w][pf] = "S"
        elif km[w][pf] == "S":
            km[w][pf] = "Q"
komplex = pd.DataFrame(km).T.reset_index().rename(columns={"index": "standort_id"})

# OEE je Anlage und Periode
oee_rows = []
for _, a in anlagen.iterrows():
    v, l, q = np.random.uniform(0.80, 0.92), np.random.uniform(0.78, 0.92), np.random.uniform(0.96, 0.995)
    for p_i, per in enumerate(PERIODEN):
        drift = 1 + 0.004 * p_i
        vv = min(0.97, v * drift * np.random.uniform(0.98, 1.02))
        ll = min(0.97, l * drift * np.random.uniform(0.98, 1.02))
        qq = min(0.999, q * np.random.uniform(0.995, 1.003))
        oee_rows.append([per, a.standort_id, a.anlage_id, round(vv, 3), round(ll, 3), round(qq, 3)])
oee = pd.DataFrame(oee_rows, columns=["periode", "standort_id", "anlage_id", "verfuegbarkeit", "leistung", "qualitaet"])

# ---------------------------------------------------------------- Bestände (TEUR) je Standort und Periode
bestand_basis = {
    "ULM": (6200, 3900, 7800), "QRO": (1500, 700, 2100), "SUZ": (1900, 1100, 2600),
    "LYO": (600, 300, 450), "BRN": (1100, 600, 1500),
}
umsatz_basis = {"ULM": 128000, "QRO": 31000, "SUZ": 36000, "LYO": 9000, "BRN": 24000}
bestand_rows = []
for s in standorte.standort_id:
    for p_i, per in enumerate(PERIODEN):
        if s in bestand_basis:
            rw, hw, fw = bestand_basis[s]
            f = 1 + 0.03 * np.sin(p_i) + (0.02 * p_i if s == "SUZ" else -0.01 * p_i if s == "ULM" else 0)
            rw, hw, fw = [round(x * f * np.random.uniform(0.95, 1.05)) for x in (rw, hw, fw)]
            hk = umsatz_basis[s] * 0.68 / 4
        else:
            rw, hw = 0, 0
            fw = round(np.random.uniform(150, 900) * (1 + 0.02 * np.sin(p_i)))
            hk = fw * np.random.uniform(5.5, 8.0)
        bestand_rows.append([per, s, rw, hw, fw, round(hk)])
bestaende = pd.DataFrame(bestand_rows, columns=["periode", "standort_id", "rohware_teur", "halbware_teur", "fertigware_teur", "herstellkosten_quartal_teur"])

# ---------------------------------------------------------------- Materialflüsse (TEUR je Quartal)
fluss_rows = []
for p_i, per in enumerate(PERIODEN):
    # Lieferant -> Werk
    for w, d in einkauf_basis.items():
        for l, v in d.items():
            val = v / 4 * (1 + werk_trend[w] * p_i) * np.random.uniform(0.9, 1.1)
            fluss_rows.append([per, l, w, "Zukauf", "Rohware", round(val)])
    # Werk -> Werk (Halbware / Fertigware)
    intra = [
        ("LYO", "ULM", "Halbware", 1400), ("LYO", "BRN", "Halbware", 350), ("SUZ", "ULM", "Halbware", 1900),
        ("SUZ", "QRO", "Fertigware", 900), ("ULM", "QRO", "Fertigware", 1700), ("ULM", "SUZ", "Halbware", 500),
        ("ULM", "BRN", "Halbware", 400), ("BRN", "QRO", "Fertigware", 600),
    ]
    for von, nach, art, v in intra:
        g = 0.04 * p_i if von == "SUZ" else -0.015 * p_i if von == "ULM" else 0
        fluss_rows.append([per, von, nach, "Intercompany", art, round(v * (1 + g) * np.random.uniform(0.9, 1.1))])
    # Werk -> Vertriebsgesellschaft
    vg_quelle = {
        "VG_DE": [("ULM", 7200)], "VG_UK": [("ULM", 1900), ("SUZ", 400)], "VG_DK": [("ULM", 900)],
        "VG_FR": [("ULM", 1600), ("LYO", 200)], "VG_ES": [("ULM", 800)], "VG_PL": [("ULM", 600)],
        "VG_IT": [("ULM", 700)], "VG_SE": [("ULM", 500)], "VG_CZ": [("ULM", 450)], "VG_NL": [("ULM", 1100)],
        "VG_ZA": [("ULM", 300), ("SUZ", 150)], "VG_AU": [("SUZ", 500)], "VG_JP": [("SUZ", 400)],
    }
    for vg, qs in vg_quelle.items():
        for w, v in qs:
            fluss_rows.append([per, w, vg, "Distribution", "Fertigware", round(v * np.random.uniform(0.9, 1.1))])
materialfluss = pd.DataFrame(fluss_rows, columns=["periode", "von_id", "nach_id", "flusstyp", "materialart", "wert_teur"])

# ---------------------------------------------------------------- Werks-KPIs je Periode
kpi_rows = []
kpi_basis = {"ULM": (0.91, 0.021, 0.72), "QRO": (0.94, 0.015, 0.81), "SUZ": (0.89, 0.028, 0.69),
             "LYO": (0.95, 0.012, 0.84), "BRN": (0.92, 0.019, 0.77)}
for w in WERKE:
    otd, aus, prod = kpi_basis[w]
    for p_i, per in enumerate(PERIODEN):
        kpi_rows.append([
            per, w,
            round(min(0.99, otd + 0.003 * p_i + np.random.uniform(-0.015, 0.015)), 3),
            round(max(0.005, aus - 0.0006 * p_i + np.random.uniform(-0.003, 0.003)), 4),
            round(prod + 0.005 * p_i + np.random.uniform(-0.02, 0.02), 3),
            round(umsatz_basis[w] / 4 * (1 + werk_trend[w] * p_i) * np.random.uniform(0.95, 1.05)),
        ])
kpis = pd.DataFrame(kpi_rows, columns=["periode", "standort_id", "liefertreue", "ausschussquote", "produktivitaet_wertschoepfung", "umsatz_teur"])

# ---------------------------------------------------------------- Datenmodell / Readme
readme = pd.DataFrame([
    ["Standorte", "Stammdaten aller Werke und Vertriebsgesellschaften inkl. Geokoordinaten", "einmalig, bei Änderung", "ERP Organisationsstruktur (Werk/Buchungskreis)"],
    ["Lieferanten", "Top Lieferanten je Warengruppe mit Standort", "jährlich", "ERP Einkauf (Kreditorenstamm)"],
    ["Produktfamilien", "Produktfamilien als Klammer für Matrix und Belastung", "einmalig", "Produkthierarchie ERP"],
    ["Komplexitaetsmatrix", "Fertigungsfähigkeit Standort x Produktfamilie: S = Serie, Q = qualifiziert/Backup, - = nicht möglich", "halbjährlich", "Workshop Werksleitung / Arbeitspläne"],
    ["Hallen", "Hallenumrisse für den Layoutplan (Meter, Ursprung links unten)", "einmalig", "Layoutplan CAD, manuell übertragen"],
    ["Anlagen", "Anlagenstamm inkl. Position im Layout, Technologie und Kapazität je Quartal", "bei Änderung", "ERP Arbeitsplätze / MES Ressourcen"],
    ["Belastung", "Kapazitätsbedarf in Stunden je Anlage, Produktfamilie und Stichtag (Ist oder Plan)", "quartalsweise", "ERP Rückmeldungen bzw. Kapazitätsplanung / MES"],
    ["OEE", "Verfügbarkeit, Leistung, Qualität je Anlage und Stichtag", "quartalsweise", "MES / BDE"],
    ["Bestaende", "Roh-, Halb-, Fertigware in TEUR je Standort; Herstellkosten zur Reichweitenberechnung", "quartalsweise", "ERP Bestandsbewertung / Controlling"],
    ["Materialfluss", "Warenströme Lieferant zu Werk, Werk zu Werk, Werk zu Vertrieb in TEUR je Quartal", "quartalsweise", "ERP Wareneingänge, IC Lieferungen"],
    ["KPIs", "Werks KPIs: Liefertreue, Ausschuss, Produktivität, Umsatz", "quartalsweise", "Controlling / QM"],
], columns=["blatt", "inhalt", "aktualisierung", "quellsystem_vorschlag"])

sheets = {
    "Readme": readme, "Standorte": standorte, "Lieferanten": lieferanten, "Produktfamilien": produktfamilien,
    "Komplexitaetsmatrix": komplex, "Hallen": hallen, "Anlagen": anlagen, "Belastung": belastung,
    "OEE": oee, "Bestaende": bestaende, "Materialfluss": materialfluss, "KPIs": kpis,
}
with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    for name, df in sheets.items():
        df.to_excel(xw, sheet_name=name, index=False)

# Formatierung im W&P Farbcode
wb = load_workbook(OUT)
head_fill = PatternFill("solid", fgColor="000055")
for ws in wb.worksheets:
    for c in ws[1]:
        c.fill = head_fill
        c.font = Font(color="FFFFFF", bold=True, name="Calibri")
        c.alignment = Alignment(vertical="center")
    ws.freeze_panes = "A2"
    for i, col in enumerate(ws.columns, 1):
        width = max(len(str(c.value)) if c.value is not None else 0 for c in list(col)[:200])
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, width + 2), 70)
wb.save(OUT)
print(f"Geschrieben: {OUT}")
for n, df in sheets.items():
    print(f"  {n:22s} {len(df):5d} Zeilen")

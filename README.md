# Planungscockpit Demo (Beispiel AG, frei erfundene Daten)

Drei Oberflächen: Produktionsnetzwerk, Bedarfsplanung, Bestandsplanung.

Dateien
- streamlit_app.py: App
- cockpit.py, d3.min.js, topojson-client.min.js, countries-50m.json: Netzwerkkarte (läuft ohne externen Kartendienst)
- opex_input.xlsx: fiktive Netzwerkdaten (Werke, Anlagen, Warenströme, Bestände)
- generate_testdata.py: erzeugt opex_input.xlsx neu (optional)
- logo.png, .streamlit/config.toml, requirements.txt

Lokal: pip install -r requirements.txt, dann streamlit run streamlit_app.py

Streamlit Community Cloud: alle Dateien flach ins Repo hochladen (inkl. Ordner .streamlit),
auf share.streamlit.io Create app, Main file streamlit_app.py, Deploy.

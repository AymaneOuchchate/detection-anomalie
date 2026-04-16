import folium
from folium.plugins import HeatMap
import webbrowser
import os
import json
import requests
import pandas as pd
import datetime

# ==========================================
# 1. CONFIGURATION
# ==========================================
FIREBASE_URL = "https://smartcity-b4b77-default-rtdb.firebaseio.com/anomalies.json"

# ==========================================
# 2. RÉCUPÉRATION DES DONNÉES (CÔTÉ PYTHON)
# ==========================================
print("⏳ Téléchargement des données depuis Firebase...")

data_for_js = []
try:
    response = requests.get(FIREBASE_URL)
    firebase_data = response.json()
    
    if firebase_data:
        # Transformation du format Firebase (Dict) vers Liste pour le JS
        for key, item in firebase_data.items():
            # On s'assure que tous les champs existent
            row = [
                item.get('date_heure', 'N/A'),
                str(item.get('latitude', 0)),
                str(item.get('longitude', 0)),
                item.get('type', 'Inconnu'),
                str(item.get('confiance', 0)),
                item.get('urgence', 'FAIBLE'),
                item.get('statut', 'NON_TRAITE')
            ]
            data_for_js.append(row)
        print(f"✅ {len(data_for_js)} anomalies récupérées du Cloud.")
    else:
        print("⚠️ Aucune donnée dans Firebase (ou base vide).")

except Exception as e:
    print(f"❌ Erreur de connexion : {e}")

# --- MODE DÉMO (SI VIDE) ---
# Si la base est vide ou erreur, on met des fausses données pour ne pas avoir un écran blanc
if not data_for_js:
    print("⚠️ Activation du MODE DÉMO (Données simulées pour l'affichage)")
    data_for_js = [
        ["2025-01-10 10:00:01", "34.0208", "-6.8416", "Pothole", "0.85", "CRITIQUE", "NON_TRAITE"],
        ["2025-01-10 10:00:05", "34.0210", "-6.8418", "Garbage", "0.65", "MOYENNE", "NON_TRAITE"],
        ["2025-01-10 10:00:10", "34.0215", "-6.8420", "Graffiti", "0.30", "FAIBLE", "TRAITE"]
    ]

# Conversion en chaîne JSON pour l'injection JS
json_data_string = json.dumps(data_for_js)

# ==========================================
# 3. CRÉATION DU WIDGET CARTE
# ==========================================
# On utilise les coordonnées du premier point pour centrer
start_lat = float(data_for_js[0][1])
start_lon = float(data_for_js[0][2])
m = folium.Map(location=[start_lat, start_lon], zoom_start=15, tiles='CartoDB dark_matter')

# Ajout des points sur la carte
heat_data = []
for row in data_for_js:
    lat, lon = float(row[1]), float(row[2])
    heat_data.append([lat, lon])
    
    color = 'green'
    if row[5] == 'CRITIQUE': color = 'red'
    elif row[5] == 'MOYENNE': color = 'orange'

    folium.CircleMarker(
        location=[lat, lon], radius=6, color=color, fill=True, fill_color=color,
        popup=f"<b>{row[3]}</b><br>{row[5]}"
    ).add_to(m)

HeatMap(heat_data, radius=15).add_to(m)
m.save("map_widget.html")

# ==========================================
# 4. GÉNÉRATION DASHBOARD FINAL
# ==========================================
try:
    with open('Untitled-1.html', 'r', encoding='utf-8') as f:
        template_html = f.read()
except FileNotFoundError:
    print("❌ Erreur : 'Untitled-1.html' introuvable.")
    exit()

# A. Injection Carte
map_injection = """
<div class="card" style="margin-bottom: 30px; overflow: hidden; padding: 0;">
    <div style="background: #1a2332; color: white; padding: 15px 28px; font-weight: 600;">🗺️ Localisation Temps Réel</div>
    <iframe src="map_widget.html" width="100%" height="450px" style="border:none;"></iframe>
</div>
<div class="charts-section"
"""
merged_html = template_html.replace('<div class="charts-section"', map_injection)

# B. Injection JAVASCRIPT (Le correctif "No Data")
# On injecte directement la variable `data_for_js` dans le code JS
js_injection = f"""
async function fetchCSV() {{
    // DONNÉES INJECTÉES PAR PYTHON (Bypass CORS & Fetch errors)
    const injectedData = {json_data_string};
    
    console.log("Chargement de " + injectedData.length + " lignes...");

    const headers = ["Date", "Lat", "Lon", "Type", "Confiance", "Urgence", "Statut"];
    
    // Headers du tableau
    const tableHead = document.getElementById("table-head");
    tableHead.innerHTML = "";
    headers.forEach(h => {{
        const th = document.createElement("th");
        th.textContent = h;
        tableHead.appendChild(th);
    }});
    const thMap = document.createElement("th");
    thMap.textContent = "Action";
    tableHead.appendChild(thMap);

    allRows = injectedData;
    
    // Recalcul des stats
    let anomaliesCount = 0;
    let faibleCount = 0;
    let moyenneCount = 0;

    allRows.forEach(row => {{
        anomaliesCount++;
        const urgence = row[5]; // Index 5 est l'urgence
        if (urgence === "FAIBLE") faibleCount++;
        if (urgence === "MOYENNE") moyenneCount++;
        if (urgence === "CRITIQUE") moyenneCount++; 
    }});

    // Mise à jour interface
    document.getElementById("total").textContent = allRows.length;
    document.getElementById("anomalies").textContent = anomaliesCount;
    document.getElementById("faible").textContent = faibleCount;
    document.getElementById("moyenne").textContent = moyenneCount;

    createCharts(anomaliesCount, 0, faibleCount, moyenneCount);

    filteredRows = [...allRows];
    displayPage(1);

    document.getElementById("loadingIndicator").style.display = "none";
    document.getElementById("dataTable").style.display = "table";
    document.getElementById("pagination").style.display = "flex";
}}
"""

# Remplacement de la fonction JS existante
merged_html = merged_html.replace('async function fetchCSV() {', js_injection + '\n function old_fetch_disabled() {')
merged_html = merged_html.replace('const response = await fetch("anomalies_detectees.csv");', '') 

output_file = "dashboard_firebase_final.html"
with open(output_file, "w", encoding="utf-8") as f:
    f.write(merged_html)

print(f"✅ Dashboard généré avec succès : {output_file}")
webbrowser.open('file://' + os.path.realpath(output_file))
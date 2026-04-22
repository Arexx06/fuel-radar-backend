import pandas as pd
import math
import random
import os

class FuelEngine:
    def __init__(self):
        print("⏳ Accensione Motore Reale: Caricamento dati locali in corso...")
        self.use_mock = False
        self.df = None
        
        try:
            percorso_prezzi = "prezzo_alle_8.csv"
            percorso_anagrafica = "anagrafica_impianti_attivi.csv"

            if not os.path.exists(percorso_prezzi) or not os.path.exists(percorso_anagrafica):
                raise FileNotFoundError("Non hai messo i file CSV nella cartella del backend!")

            print("   -> Lettura Anagrafica...")
            self.anagrafica = pd.read_csv(percorso_anagrafica, sep='|', skiprows=1, on_bad_lines='skip', encoding='utf-8')
            self.anagrafica = self.anagrafica[['idImpianto', 'Bandiera', 'Indirizzo', 'Comune', 'Latitudine', 'Longitudine']]
            self.anagrafica.columns = ['idImpianto', 'Bandiera', 'Indirizzo', 'Comune', 'Lat', 'Lon']
            
            print("   -> Lettura Prezzi...")
            self.prezzi = pd.read_csv(percorso_prezzi, sep='|', skiprows=1, on_bad_lines='skip', encoding='utf-8')
            self.prezzi = self.prezzi.iloc[:, :5]
            self.prezzi.columns = ['idImpianto', 'descCarburante', 'prezzo', 'isSelf', 'dtComu']

            self.anagrafica['Lat'] = pd.to_numeric(self.anagrafica['Lat'], errors='coerce')
            self.anagrafica['Lon'] = pd.to_numeric(self.anagrafica['Lon'], errors='coerce')
            self.anagrafica = self.anagrafica.dropna(subset=['Lat', 'Lon'])

            self.prezzi = self.prezzi[self.prezzi['isSelf'] == 1]
            
            self.df = pd.merge(self.prezzi, self.anagrafica, on='idImpianto')
            print(f"✅ Dati reali pronti! {len(self.df)} distributori attivi in Italia caricati in memoria.")

        except Exception as e:
            print(f"❌ Errore inaspettato: {e}")
            print("🔄 Attivazione Modalità SIMULAZIONE.")
            self.use_mock = True

    def haversine(self, lat1, lon1, lat2, lon2):
        R = 6371.0
        dLat = math.radians(lat2 - lat1)
        dLon = math.radians(lon2 - lon1)
        a = math.sin(dLat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dLon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def search_stations(self, user_lat, user_lon, fuel_type, consumption, target_mode, target_value, max_radius):
        if self.use_mock or self.df is None or self.df.empty:
            return self._mock_search(user_lat, user_lon, fuel_type, consumption, target_mode, target_value, max_radius)

        fuel_map = {'Benzina': 'Benzina', 'Diesel': 'Gasolio', 'GPL': 'GPL', 'Metano': 'Metano'}
        target_fuel = fuel_map.get(fuel_type, 'Gasolio')

        df_filtered = self.df[self.df['descCarburante'] == target_fuel].copy()

        lat_margin = (max_radius / 111.0) + 0.1
        lon_margin = (max_radius / (111.0 * math.cos(math.radians(user_lat)))) + 0.1
        
        df_local = df_filtered[
            (df_filtered['Lat'].between(user_lat - lat_margin, user_lat + lat_margin)) &
            (df_filtered['Lon'].between(user_lon - lon_margin, user_lon + lon_margin))
        ]

        stations = []
        for _, row in df_local.iterrows():
            dist_km = self.haversine(user_lat, user_lon, row['Lat'], row['Lon'])
            
            if dist_km <= max_radius:
                price = row['prezzo']
                
                if target_mode == 'budget':
                    liters_bought = target_value / price
                else:
                    liters_bought = target_value
                    
                liters_burned = (dist_km * 2) / consumption
                net_liters = liters_bought - liters_burned

                if net_liters > 0:
                    stations.append({
                        "brand": str(row['Bandiera']),
                        "address": f"{row['Indirizzo']}, {row['Comune']}",
                        "price": round(price, 3),
                        "distance": round(dist_km, 1),
                        "net_liters": round(net_liters, 2),
                        "lat": row['Lat'],
                        "lon": row['Lon'],
                        "last_update": str(row['dtComu']),
                        "service": "Self-Service" if row['isSelf'] == 1 else "Servito"
                    })

        stations.sort(key=lambda x: x['net_liters'], reverse=True)
        return stations[:10]

    def _mock_search(self, user_lat, user_lon, fuel_type, consumption, target_mode, target_value, max_radius):
        stations = []
        brands = ["Eni", "Q8", "IP", "Esso", "Pompa Bianca", "Tamoil"]
        for i in range(5):
            dist_km = random.uniform(1.0, max_radius)
            base_price = 1.75 if fuel_type == 'Diesel' else 1.85
            price = base_price + random.uniform(-0.10, 0.15)
            
            if target_mode == 'budget':
                liters_bought = target_value / price
            else:
                liters_bought = target_value
                
            liters_burned = (dist_km * 2) / consumption
            net_liters = liters_bought - liters_burned
            
            angle = random.uniform(0, 2 * math.pi)
            offset_lat = (dist_km / 111.0) * math.cos(angle)
            offset_lon = (dist_km / (111.0 * math.cos(math.radians(user_lat)))) * math.sin(angle)

            stations.append({
                "brand": random.choice(brands),
                "address": f"Viale della Prova {random.randint(1, 100)} (SIMULATO)",
                "price": round(price, 3),
                "distance": round(dist_km, 1),
                "net_liters": round(net_liters, 2),
                "lat": user_lat + offset_lat,
                "lon": user_lon + offset_lon,
                "last_update": "2026-04-21 08:00:00",
                "service": "Self-Service"
            })
        stations.sort(key=lambda x: x['net_liters'], reverse=True)
        return stations
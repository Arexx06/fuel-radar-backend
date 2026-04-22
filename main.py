from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from engine import FuelEngine
from aggiorna import aggiorna_file
import os
from datetime import datetime, time, timedelta

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inizializziamo il motore VUOTO all'avvio
engine = FuelEngine()

def verifica_e_aggiorna():
    """Ritorna True se ha scaricato nuovi file, False se ha usato i vecchi"""
    percorso = "prezzo_alle_8.csv"
    ora_target = time(9, 30)
    adesso = datetime.now()
    
    if adesso.time() >= ora_target:
        data_richiesta = adesso.date()
    else:
        data_richiesta = adesso.date() - timedelta(days=1)
        
    if not os.path.exists(percorso):
        print("🔄 Dati assenti. Lancio primo download...")
        aggiorna_file()
        return True # Ha aggiornato!

    timestamp_file = os.path.getmtime(percorso)
    data_file = datetime.fromtimestamp(timestamp_file).date()
    
    if data_file < data_richiesta:
        print(f"🔄 Dati obsoleti. Lancio aggiornamento ministeriale...")
        aggiorna_file()
        return True # Ha aggiornato!
    else:
        print("✅ Dati già freschi. Nessun download necessario.")
        return False # Non ha aggiornato

@app.get("/search")
def search(lat: float, lon: float, fuel: str, consumption: float, target_mode: str, target_value: float, radius: float):
    print(f"🔍 Nuova ricerca richiesta da un utente! Controllo freschezza dati...")
    
    # 1. Controlliamo se serve aggiornare
    ha_aggiornato = verifica_e_aggiorna()
    
    # 2. Se ha scaricato file nuovi, RICARICHIAMO il file nella RAM di Python
    if ha_aggiornato:
        print("⚙️ Riavvio del motore in corso per caricare i nuovi file...")
        global engine
        engine = FuelEngine() # Questo ricarica i CSV in Pandas
        
    # 3. Finalmente, eseguiamo la ricerca
    return engine.search_stations(lat, lon, fuel, consumption, target_mode, target_value, radius)
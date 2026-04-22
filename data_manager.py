import pandas as pd
import requests
from io import StringIO
import os

URL_ANA = "https://www.mimit.gov.it/images/exportCSV/anagrafica_impianti_attivi.csv"
URL_PRE = "https://www.mimit.gov.it/images/exportCSV/prezzo_alle_8.csv"

def update_fuel_data():
    print("Download dati dal Ministero in corso...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    def fetch_and_clean(url):
        r = requests.get(url, headers=headers, timeout=15)
        lines = r.text.splitlines()
        start_idx = 0
        for i, line in enumerate(lines[:10]):
            if 'idimpianto' in line.lower():
                start_idx = i
                break
        df = pd.read_csv(StringIO("\n".join(lines[start_idx:])), sep='|', on_bad_lines='skip', low_memory=False)
        df.columns = df.columns.str.strip().str.lower()
        return df

    try:
        df_ana = fetch_and_clean(URL_ANA)
        df_pre = fetch_and_clean(URL_PRE)
        
        # CORREZIONE: Convertiamo prima in stringa per evitare l'errore del floating point
        df_ana['lat'] = pd.to_numeric(df_ana['latitudine'].astype(str).str.replace(',', '.'), errors='coerce')
        df_ana['lon'] = pd.to_numeric(df_ana['longitudine'].astype(str).str.replace(',', '.'), errors='coerce')
        df_ana = df_ana.dropna(subset=['lat', 'lon'])
        
        df_pre['prezzo'] = pd.to_numeric(df_pre['prezzo'].astype(str).str.replace(',', '.'), errors='coerce')
        
        if not os.path.exists('data'): os.makedirs('data')
        df_ana[['idimpianto', 'bandiera', 'indirizzo', 'comune', 'lat', 'lon']].to_parquet('data/anagrafica.parquet')
        df_pre.to_parquet('data/prezzi.parquet')
        print("Dati aggiornati e salvati in /data")
        return True
    except Exception as e:
        print(f"Errore aggiornamento: {e}")
        return False

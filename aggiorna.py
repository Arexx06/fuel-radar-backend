from playwright.sync_api import sync_playwright

def aggiorna_file():
    print("🤖 Avvio del browser fantasma...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
    headless=True,
    args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
)
        # Creiamo un contesto che accetta i download
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()

        try:
            # PASSO 1: Visitiamo la homepage per superare il controllo "Sei umano?" del Firewall
            print("🛡️  Risoluzione controlli di sicurezza (Cloudflare/Firewall)...")
            page.goto("https://www.mimit.gov.it", wait_until="domcontentloaded", timeout=60000)

            # PASSO 2: Scarichiamo l'Anagrafica usando un trucco Javascript
            print("📥 Scaricamento Anagrafica in corso (ci vorrà un po', il file è grande)...")
            url_ana = "https://www.mimit.gov.it/images/exportCSV/anagrafica_impianti_attivi.csv"
            with page.expect_download(timeout=120000) as download_info:
                page.evaluate(f"window.location.href = '{url_ana}'")
            
            download_info.value.save_as("anagrafica_impianti_attivi.csv")
            print("   ✅ Anagrafica aggiornata!")

            # PASSO 3: Scarichiamo i Prezzi
            print("📥 Scaricamento Prezzi in corso...")
            url_prezzi = "https://www.mimit.gov.it/images/exportCSV/prezzo_alle_8.csv"
            with page.expect_download(timeout=120000) as download_info:
                page.evaluate(f"window.location.href = '{url_prezzi}'")
            
            download_info.value.save_as("prezzo_alle_8.csv")
            print("   ✅ Prezzi aggiornati!")

        except Exception as e:
            print(f"❌ Errore durante l'operazione: {e}")
        finally:
            # Spegniamo il browser per liberare la memoria del PC
            browser.close()
            print("🏁 Operazione completata.")

if __name__ == "__main__":
    aggiorna_file()
"""
Test-Modul für die KostenstellenAnalyse-API

Dieses Modul enthält Tests für die KostenstellenAnalyse-API-Endpunkte.
"""

import requests
import json
import logging
import sys
import os

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# API-Basis-URL
BASE_URL = "http://localhost:7007"

def test_find_kostenstellen_analyse():
    """
    Testet den Endpunkt zum Suchen von KostenstellenAnalyse-Einträgen.
    """
    logger.info("Teste GET /api/kostenstellen_analyse")
    
    # Anfrage ohne Parameter (sollte alle Einträge zurückgeben)
    response = requests.get(f"{BASE_URL}/api/kostenstellen_analyse")
    
    # Prüfen, ob die Anfrage erfolgreich war
    if response.status_code == 200:
        data = response.json()
        logger.info(f"Erfolg! {data.get('count', 0)} Einträge gefunden.")
        logger.info(f"Erster Eintrag: {json.dumps(data['data'][0] if data.get('data') and len(data['data']) > 0 else {}, indent=2)}")
    else:
        logger.error(f"Fehler! Status-Code: {response.status_code}")
        logger.error(f"Antwort: {response.text}")
    
    # Anfrage mit Parametern
    params = {
        "jahr": 2023,
        "monat": 1
    }
    
    response = requests.get(f"{BASE_URL}/api/kostenstellen_analyse", params=params)
    
    # Prüfen, ob die Anfrage erfolgreich war
    if response.status_code == 200:
        data = response.json()
        logger.info(f"Erfolg mit Parametern! {data.get('count', 0)} Einträge gefunden.")
        logger.info(f"Erster Eintrag: {json.dumps(data['data'][0] if data.get('data') and len(data['data']) > 0 else {}, indent=2)}")
    else:
        logger.error(f"Fehler mit Parametern! Status-Code: {response.status_code}")
        logger.error(f"Antwort: {response.text}")

def test_upsert_kostenstellen_analyse():
    """
    Testet den Endpunkt zum Erstellen/Aktualisieren von KostenstellenAnalyse-Einträgen.
    """
    logger.info("Teste POST /api/kostenstellen_analyse/upsert")
    
    # Zuerst einen Eintrag suchen, den wir aktualisieren können
    response = requests.get(f"{BASE_URL}/api/kostenstellen_analyse")
    
    if response.status_code == 200:
        data = response.json()
        if data.get('data') and len(data['data']) > 0:
            # Ersten Eintrag für Update verwenden
            entry = data['data'][0]
            entry_id = entry.get('ID')
            
            if entry_id:
                logger.info(f"Aktualisiere Eintrag mit ID {entry_id}")
                
                # Einige Felder aktualisieren
                update_data = {
                    "ID": entry_id,
                    "Kostenstelle": entry.get('Kostenstelle'),
                    "Monat": entry.get('Monat'),
                    "Jahr": entry.get('Jahr'),
                    "Aktueller_Abschlag": "80000.00"  # Vorhandene Spalte verwenden
                }
                
                # Update-Anfrage senden
                update_response = requests.post(
                    f"{BASE_URL}/api/kostenstellen_analyse/upsert",
                    json=update_data
                )
                
                # Prüfen, ob die Anfrage erfolgreich war
                if update_response.status_code == 200:
                    update_result = update_response.json()
                    logger.info(f"Update erfolgreich! Operation: {update_result.get('operation')}")
                    logger.info(f"Aktualisierte Daten: {json.dumps(update_result.get('data', {}), indent=2)}")
                else:
                    logger.error(f"Update fehlgeschlagen! Status-Code: {update_response.status_code}")
                    logger.error(f"Antwort: {update_response.text}")
    
    # Neuen Eintrag erstellen
    new_entry = {
        "Kostenstelle": 99999,
        "Name_kst": "Test-Kostenstelle",
        "Monat": 12,
        "Jahr": 2023,
        "Aktueller_Abschlag": "50000.00",  # Vorhandene Spalte verwenden
        "SitzeID": 1
    }
    
    # Insert-Anfrage senden
    insert_response = requests.post(
        f"{BASE_URL}/api/kostenstellen_analyse/upsert",
        json=new_entry
    )
    
    # Prüfen, ob die Anfrage erfolgreich war
    if insert_response.status_code == 200:
        insert_result = insert_response.json()
        logger.info(f"Insert erfolgreich! Operation: {insert_result.get('operation')}")
        logger.info(f"Neue Daten: {json.dumps(insert_result.get('data', {}), indent=2)}")
        
        # ID des neuen Eintrags speichern
        new_id = insert_result.get('data', {}).get('ID')
        
        if new_id:
            # Eintrag wieder löschen (falls möglich)
            # Hier könnte ein DELETE-Endpunkt verwendet werden, falls vorhanden
            pass
    else:
        logger.error(f"Insert fehlgeschlagen! Status-Code: {insert_response.status_code}")
        logger.error(f"Antwort: {insert_response.text}")

def run_tests():
    """
    Führt alle Tests aus.
    """
    logger.info("Starte Tests für die KostenstellenAnalyse-API")
    
    try:
        # Teste den Endpunkt zum Suchen von KostenstellenAnalyse-Einträgen
        test_find_kostenstellen_analyse()
        
        # Teste den Endpunkt zum Erstellen/Aktualisieren von KostenstellenAnalyse-Einträgen
        test_upsert_kostenstellen_analyse()
        
        logger.info("Tests abgeschlossen!")
    except Exception as e:
        logger.error(f"Fehler beim Ausführen der Tests: {str(e)}")

if __name__ == "__main__":
    run_tests()

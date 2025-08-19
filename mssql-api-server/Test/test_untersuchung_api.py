"""
Test für die Untersuchung-API.
Testet die Endpunkte /api/untersuchung und /api/untersuchung/upsert.
"""
import requests
import json
import logging
import sys
from datetime import datetime

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Konfiguration
BASE_URL = "http://192.168.1.67:7007"  # Anpassen an die tatsächliche Server-IP
DATABASE = "SQLHK"  # Die Datenbank, in der die Untersuchung-Tabelle liegt

def change_database(database):
    """Wechselt zur angegebenen Datenbank."""
    url = f"{BASE_URL}/api/change_database"
    payload = {"database": database}
    headers = {"Content-Type": "application/json"}
    
    logger.info(f"Wechsle zur {database}-Datenbank...")
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    result = response.json()
    
    if result.get('success', False):
        logger.info(f"Erfolgreich zur {database}-Datenbank gewechselt")
        return True
    else:
        logger.error(f"Fehler beim Wechseln zur {database}-Datenbank: {result.get('error')}")
        return False

def get_untersuchungen(params=None):
    """Ruft Untersuchungen mit den angegebenen Parametern ab."""
    url = f"{BASE_URL}/api/untersuchung"
    
    logger.info(f"Abfrage der Untersuchungen mit Parametern: {params or {}}")
    logger.info(f"API-URL: {url}")
    
    if params:
        response = requests.get(url, params=params)
    else:
        response = requests.get(url)
    
    result = response.json()
    
    if result.get('success', False):
        untersuchungen = result.get('data', [])
        logger.info(f"{len(untersuchungen)} Untersuchungen gefunden")
        return untersuchungen
    else:
        logger.error(f"Fehler beim Abrufen der Untersuchungen: {result.get('error')}")
        return []

def upsert_untersuchung(data):
    """Erstellt oder aktualisiert eine Untersuchung."""
    url = f"{BASE_URL}/api/untersuchung/upsert"
    headers = {"Content-Type": "application/json"}
    
    logger.info(f"Upsert einer Untersuchung mit Daten: {data}")
    logger.info(f"API-URL: {url}")
    
    response = requests.post(url, data=json.dumps(data), headers=headers)
    result = response.json()
    
    if result.get('success', False):
        logger.info(f"Untersuchung erfolgreich erstellt/aktualisiert: {result}")
        return result
    else:
        logger.error(f"Fehler beim Erstellen/Aktualisieren der Untersuchung: {result.get('error')}")
        return result

def main():
    """Hauptfunktion für den Test der Untersuchung-API."""
    print(f"Rufe alle Untersuchungen vom Server {BASE_URL} über die API ab...")
    
    # Direkt Untersuchungen abrufen - die API wechselt intern zur richtigen Datenbank
    untersuchungen = get_untersuchungen()
    
    if untersuchungen:
        print(f"{len(untersuchungen)} Untersuchungen gefunden:")
        for u in untersuchungen:
            print(f"ID: {u.get('UntersuchungID')}, Datum: {u.get('Datum')}, Patient: {u.get('PatientID')}")
    else:
        print("Keine Untersuchungen gefunden.")
    
    # Mit Datum-Filter für den heutigen Tag
    today = datetime.now().strftime("%d.%m.%Y")
    print(f"\nRufe Untersuchungen für heute ({today}) ab...")
    
    untersuchungen_heute = get_untersuchungen({"Datum": today})
    
    if untersuchungen_heute:
        print(f"{len(untersuchungen_heute)} Untersuchungen für heute gefunden:")
        for u in untersuchungen_heute:
            print(f"ID: {u.get('UntersuchungID')}, Datum: {u.get('Datum')}, Patient: {u.get('PatientID')}")
    else:
        print(f"Keine Untersuchungen für heute ({today}) gefunden.")
    
    # Untersuchung für das heutige Datum erstellen
    print(f"\nErstelle eine neue Untersuchung für heute ({today})...")
    
    new_untersuchung = {
        "Datum": today,
        "PatientID": 12860,  # Eine gültige PatientID verwenden
        "HerzkatheterID": 1,
        "UntersucherAbrechnungID": 1,
        "ZuweiserID": 2,
        "UntersuchungartID": 1,
        "Roentgen": 1,
        "Herzteam": 1,
        "Materialpreis": 150.75,
        "DRGID": 1
    }
    
    result = upsert_untersuchung(new_untersuchung)
    
    if result.get('success', False):
        print(f"Untersuchung erfolgreich erstellt/aktualisiert:")
        print(f"Operation: {result.get('operation')}")
        print(f"Daten: {json.dumps(result.get('data'), indent=2)}")
    else:
        print(f"Fehler beim Erstellen/Aktualisieren der Untersuchung: {result.get('error')}")
    
    # Nochmal alle Untersuchungen für heute abrufen, um zu sehen, ob die neue dabei ist
    print("\nRufe alle Untersuchungen für heute erneut ab...")
    untersuchungen_heute = get_untersuchungen({"Datum": today})
    
    if untersuchungen_heute:
        print(f"{len(untersuchungen_heute)} Untersuchungen für heute gefunden:")
        for u in untersuchungen_heute:
            print(f"ID: {u.get('UntersuchungID')}, Datum: {u.get('Datum')}, Patient: {u.get('PatientID')}")
    else:
        print(f"Keine Untersuchungen für heute gefunden.")

if __name__ == "__main__":
    main()

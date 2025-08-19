"""
Manueller Test für die Untersuchung-API.
"""
import requests
import json
import logging

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Basis-URL für die API
BASE_URL = "http://localhost:7007"

def test_upsert_untersuchung():
    """
    Testet den POST /api/untersuchung/upsert Endpunkt.
    """
    logger.info("Teste POST /api/untersuchung/upsert")
    
    # Daten für die Untersuchung
    data = {
        "Datum": "01.08.2025",
        "PatientID": 99999,
        "HerzkatheterID": 1,
        "UntersucherAbrechnungID": 1,
        "UntersuchungartID": 1
    }
    
    # API-Anfrage senden
    try:
        response = requests.post(f"{BASE_URL}/api/untersuchung/upsert", json=data)
        
        # Antwort ausgeben
        logger.info(f"Status Code: {response.status_code}")
        logger.info(f"Response Headers: {response.headers}")
        logger.info(f"Response Body: {response.text}")
        
        # Wenn die Antwort JSON ist, formatiert ausgeben
        try:
            json_response = response.json()
            logger.info(f"JSON Response: {json.dumps(json_response, indent=2)}")
        except:
            logger.warning("Antwort ist kein gültiges JSON")
    except Exception as e:
        logger.error(f"Fehler beim Senden der Anfrage: {str(e)}")

if __name__ == "__main__":
    test_upsert_untersuchung()

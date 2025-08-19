"""
Tests für die Untersuchung-API.
"""
import logging
import json
import requests
import sys
import os

# Logging einrichten
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Basis-URL für die API
BASE_URL = "http://localhost:7007"

def test_get_untersuchung():
    """
    Testet den GET /api/untersuchung Endpunkt ohne Parameter.
    Erwartet eine Liste von Untersuchungen.
    """
    logger.info("Teste GET /api/untersuchung")
    
    # API-Anfrage senden
    response = requests.get(f"{BASE_URL}/api/untersuchung")
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert response.status_code == 200, f"Fehler: Status {response.status_code}"
    
    # Antwort als JSON parsen
    data = response.json()
    
    # Prüfen, ob die Antwort die erwarteten Felder enthält
    assert "success" in data, "Fehler: Feld 'success' fehlt"
    assert "count" in data, "Fehler: Feld 'count' fehlt"
    assert "data" in data, "Fehler: Feld 'data' fehlt"
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert data["success"] is True, "Fehler: Anfrage nicht erfolgreich"
    
    # Prüfen, ob Daten zurückgegeben wurden
    assert isinstance(data["data"], list), "Fehler: 'data' ist keine Liste"
    
    # Log der Anzahl der gefundenen Einträge
    logger.info(f"Erfolg! {data['count']} Einträge gefunden.")
    
    # Ersten Eintrag ausgeben, wenn vorhanden
    if data["count"] > 0:
        logger.info(f"Erster Eintrag: {json.dumps(data['data'][0], indent=2)}")
    else:
        logger.info("Keine Einträge gefunden.")

def test_get_untersuchung_with_params():
    """
    Testet den GET /api/untersuchung Endpunkt mit Parametern.
    Erwartet eine gefilterte Liste von Untersuchungen.
    """
    logger.info("Teste GET /api/untersuchung mit Parametern")
    
    # Parameter für die Anfrage
    params = {
        "PatientID": 1,  # Existierender oder nicht existierender PatientID
        "UntersuchungartID": 1
    }
    
    # API-Anfrage senden
    response = requests.get(f"{BASE_URL}/api/untersuchung", params=params)
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert response.status_code == 200, f"Fehler: Status {response.status_code}"
    
    # Antwort als JSON parsen
    data = response.json()
    
    # Prüfen, ob die Antwort die erwarteten Felder enthält
    assert "success" in data, "Fehler: Feld 'success' fehlt"
    assert "count" in data, "Fehler: Feld 'count' fehlt"
    assert "data" in data, "Fehler: Feld 'data' fehlt"
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert data["success"] is True, "Fehler: Anfrage nicht erfolgreich"
    
    # Prüfen, ob Daten zurückgegeben wurden
    assert isinstance(data["data"], list), "Fehler: 'data' ist keine Liste"
    
    # Log der Anzahl der gefundenen Einträge
    logger.info(f"Erfolg mit Parametern! {data['count']} Einträge gefunden.")
    
    # Ersten Eintrag ausgeben, wenn vorhanden
    if data["count"] > 0:
        logger.info(f"Erster Eintrag: {json.dumps(data['data'][0], indent=2)}")
    else:
        logger.info("Keine Einträge gefunden.")

def test_upsert_untersuchung_update():
    """
    Testet den POST /api/untersuchung/upsert Endpunkt zum Aktualisieren einer Untersuchung.
    Erwartet eine erfolgreiche Aktualisierung.
    """
    logger.info("Teste POST /api/untersuchung/upsert")
    
    # Zuerst eine bestehende Untersuchung abrufen
    response = requests.get(f"{BASE_URL}/api/untersuchung")
    data = response.json()
    
    if data["count"] == 0:
        logger.warning("Keine Untersuchungen zum Aktualisieren gefunden. Test wird übersprungen.")
        return
    
    # Erste Untersuchung auswählen
    untersuchung = data["data"][0]
    untersuchung_id = untersuchung["UntersuchungID"]
    
    logger.info(f"Aktualisiere Untersuchung mit ID {untersuchung_id}")
    
    # Daten für die Aktualisierung vorbereiten
    # Wir behalten die gleichen eindeutigen Felder bei, ändern aber den Materialpreis
    update_data = {
        "UntersuchungID": untersuchung_id,
        "Datum": untersuchung["Datum"],
        "PatientID": untersuchung["PatientID"],
        "HerzkatheterID": untersuchung["HerzkatheterID"],
        "UntersucherAbrechnungID": untersuchung["UntersucherAbrechnungID"],
        "UntersuchungartID": untersuchung["UntersuchungartID"],
        "Materialpreis": untersuchung["Materialpreis"]  # Wir ändern den Preis nicht wirklich, um keine Daten zu verfälschen
    }
    
    # API-Anfrage senden
    response = requests.post(f"{BASE_URL}/api/untersuchung/upsert", json=update_data)
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert response.status_code == 200, f"Fehler: Status {response.status_code}"
    
    # Antwort als JSON parsen
    result = response.json()
    
    # Prüfen, ob die Antwort die erwarteten Felder enthält
    assert "success" in result, "Fehler: Feld 'success' fehlt"
    assert "operation" in result, "Fehler: Feld 'operation' fehlt"
    assert "data" in result, "Fehler: Feld 'data' fehlt"
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert result["success"] is True, "Fehler: Anfrage nicht erfolgreich"
    
    # Prüfen, ob es ein Update war
    assert result["operation"] == "update", f"Fehler: Operation ist {result['operation']}, erwartet wurde 'update'"
    
    # Log der aktualisierten Daten
    logger.info(f"Update erfolgreich! Operation: {result['operation']}")
    logger.info(f"Aktualisierte Daten: {json.dumps(result['data'], indent=2)}")

def test_upsert_untersuchung_insert():
    """
    Testet den POST /api/untersuchung/upsert Endpunkt zum Erstellen einer neuen Untersuchung.
    Erwartet eine erfolgreiche Erstellung.
    """
    logger.info("Teste POST /api/untersuchung/upsert für Insert")
    
    # Daten für die neue Untersuchung
    # Wir verwenden eine hohe PatientID, um sicherzustellen, dass es sich um einen neuen Eintrag handelt
    # und eine eindeutige Kombination aus Datum, PatientID, HerzkatheterID, UntersucherAbrechnungID und UntersuchungartID
    new_data = {
        "Datum": "31.12.2023",
        "PatientID": 99999,  # Hohe ID, die wahrscheinlich nicht existiert
        "HerzkatheterID": 1,
        "UntersucherAbrechnungID": 1,
        "UntersuchungartID": 1,
        "ZuweiserID": 2,
        "Materialpreis": 50000.00,
        "Name_kst": "Test-Untersuchung"  # Zusätzliches Feld, falls vorhanden
    }
    
    # API-Anfrage senden
    response = requests.post(f"{BASE_URL}/api/untersuchung/upsert", json=new_data)
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert response.status_code == 200, f"Fehler: Status {response.status_code}"
    
    # Antwort als JSON parsen
    result = response.json()
    
    # Prüfen, ob die Antwort die erwarteten Felder enthält
    assert "success" in result, "Fehler: Feld 'success' fehlt"
    assert "operation" in result, "Fehler: Feld 'operation' fehlt"
    assert "data" in result, "Fehler: Feld 'data' fehlt"
    
    # Prüfen, ob die Anfrage erfolgreich war
    assert result["success"] is True, "Fehler: Anfrage nicht erfolgreich"
    
    # Log der neuen Daten
    logger.info(f"Insert erfolgreich! Operation: {result['operation']}")
    logger.info(f"Neue Daten: {json.dumps(result['data'], indent=2)}")

if __name__ == "__main__":
    logger.info("Starte Tests für die Untersuchung-API")
    
    # Tests ausführen
    test_get_untersuchung()
    test_get_untersuchung_with_params()
    test_upsert_untersuchung_update()
    test_upsert_untersuchung_insert()
    
    logger.info("Tests abgeschlossen!")

"""
Test-Skript für die Buchungen-API

Dieses Skript testet die API-Endpunkte für Buchungen:
- GET /api/buchungen
- POST /api/buchungen/upsert

Es überprüft die korrekte Funktionalität der automatischen Generierung von Bemerkungen
und Rechnungsnummern für verschiedene ArtRechnung-Codes.
"""

import sys
import os
import requests
import json
import logging
from datetime import datetime, timedelta

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Basis-URL für die API
BASE_URL = "http://localhost:7007"

def test_find_buchungen():
    """Test für den GET /api/buchungen Endpunkt"""
    logger.info("Teste GET /api/buchungen...")
    
    # Test 1: Alle Buchungen abrufen
    response = requests.get(f"{BASE_URL}/api/buchungen")
    result = response.json()
    
    assert response.status_code == 200, f"Fehler beim Abrufen aller Buchungen: {response.text}"
    assert result["success"] is True, "API meldet keinen Erfolg"
    
    logger.info(f"Alle Buchungen abgerufen: {len(result.get('buchungen', []))} Einträge gefunden")
    
    # Test 2: Buchungen nach factorial_id filtern
    factorial_id = 6509  # Beispiel-ID aus den Daten
    response = requests.get(f"{BASE_URL}/api/buchungen", params={"factorial_id": factorial_id})
    result = response.json()
    
    assert response.status_code == 200, f"Fehler beim Filtern nach factorial_id: {response.text}"
    assert result["success"] is True, "API meldet keinen Erfolg"
    
    buchungen = result.get("buchungen", [])
    if buchungen:
        for buchung in buchungen:
            assert buchung["factorial_id"] == factorial_id, f"Falsche factorial_id: {buchung['factorial_id']}"
    
    logger.info(f"Buchungen für factorial_id {factorial_id} abgerufen: {len(buchungen)} Einträge gefunden")
    
    # Test 3: Buchungen nach ArtRechnung filtern
    art_rechnung = 1100  # Beispiel-ArtRechnung aus den Daten
    response = requests.get(f"{BASE_URL}/api/buchungen", params={"art_rechnung": art_rechnung})
    result = response.json()
    
    assert response.status_code == 200, f"Fehler beim Filtern nach ArtRechnung: {response.text}"
    assert result["success"] is True, "API meldet keinen Erfolg"
    
    buchungen = result.get("buchungen", [])
    if buchungen:
        for buchung in buchungen:
            assert buchung["ArtRechnung"] == art_rechnung, f"Falsche ArtRechnung: {buchung['ArtRechnung']}"
    
    logger.info(f"Buchungen für ArtRechnung {art_rechnung} abgerufen: {len(buchungen)} Einträge gefunden")
    
    return True

def test_upsert_buchung():
    """Test für den POST /api/buchungen/upsert Endpunkt"""
    logger.info("Teste POST /api/buchungen/upsert...")
    
    # Testdaten für verschiedene ArtRechnung-Codes
    test_cases = [
        {
            "name": "Privatabrechnung (1100)",
            "data": {
                "factorial_id": 6509,
                "ArtRechnung": 1100,
                "Betrag": 1394.12,
                "Datumvon": "2024-01-01",
                "Datumbis": "2024-01-31"
            },
            "expected_bemerkung_pattern": "Privatabrechnung 1/2024",
            "expected_rechnungsnummer_pattern": "-1-2024-1100",
            "expected_saldo": "P"
        },
        {
            "name": "Katheterinterventionsverguetung (9530)",
            "data": {
                "factorial_id": 6507,
                "ArtRechnung": 9530,
                "Betrag": 3200.00,
                "Datumvon": "2024-12-01",
                "Datumbis": "2024-12-31"
            },
            "expected_bemerkung_pattern": "Katheterinterventionsverguetung 12/2024",
            "expected_rechnungsnummer_pattern": "-12-2024-9530",
            "expected_saldo": "P"
        },
        {
            "name": "Kathetermaterialmonatsabrechnung (9531)",
            "data": {
                "factorial_id": 9893,
                "ArtRechnung": 9531,
                "Betrag": 500.00,
                "Datumvon": "2024-12-01",
                "Datumbis": "2024-12-31"
            },
            "expected_bemerkung_pattern": "Kathetermaterialmonatsabrechnung 12/2024",
            "expected_rechnungsnummer_pattern": "-12-2024-9531",
            "expected_saldo": "M"
        },
        {
            "name": "Monatsabrechnung (9500)",
            "data": {
                "factorial_id": 6507,
                "ArtRechnung": 9500,
                "Betrag": 135724.49,
                "Datumvon": "2025-01-01",
                "Datumbis": "2025-01-31"
            },
            "expected_bemerkung_pattern": "Monatsabrechnung 1/2025",
            "expected_rechnungsnummer_pattern": "-sandrock-1-2025",
            "expected_saldo": "P"
        },
        {
            "name": "Monatsabrechnung (9501)",
            "data": {
                "factorial_id": 6518,
                "ArtRechnung": 9501,
                "Betrag": 20025.60,
                "Datumvon": "2025-01-01",
                "Datumbis": "2025-01-31"
            },
            "expected_bemerkung_pattern": "Monatsabrechnung 1/2025",
            "expected_rechnungsnummer_pattern": "-gasplmayr-1-2025",
            "expected_saldo": "M"
        },
        {
            "name": "Verwaltung (9101)",
            "data": {
                "factorial_id": 6506,
                "ArtRechnung": 9101,
                "Betrag": 45000.00,
                "Datumvon": "2025-01-01",
                "Datumbis": "2025-01-31"
            },
            "expected_bemerkung_pattern": "Verwaltung Januar",
            "expected_rechnungsnummer_pattern": "01-2025",
            "expected_saldo": "M"
        },
        {
            "name": "LSI (9102)",
            "data": {
                "factorial_id": 6506,
                "ArtRechnung": 9102,
                "Betrag": 50000.00,
                "Datumvon": "2025-01-01",
                "Datumbis": "2025-01-31"
            },
            "expected_bemerkung_pattern": "LSI Januar",
            "expected_rechnungsnummer_pattern": "01-2025",
            "expected_saldo": "M"
        },
        {
            "name": "Monatsabrechnung (9002)",
            "data": {
                "factorial_id": 16126,
                "ArtRechnung": 9002,
                "Betrag": 0.00,
                "Datumvon": "2024-12-01",
                "Datumbis": "2024-12-31"
            },
            "expected_bemerkung_pattern": "Monatsabrechnung 12/2024",
            "expected_rechnungsnummer_pattern": "-mekkhala-12-2024",
            "expected_saldo": "0"
        }
    ]
    
    for test_case in test_cases:
        logger.info(f"Teste {test_case['name']}...")
        
        # Buchung erstellen oder aktualisieren
        response = requests.post(f"{BASE_URL}/api/buchungen/upsert", json=test_case["data"])
        result = response.json()
        
        assert response.status_code == 200, f"Fehler beim Upsert: {response.text}"
        assert result["success"] is True, f"API meldet keinen Erfolg: {result.get('error', 'Unbekannter Fehler')}"
        
        # Ergebnis überprüfen
        buchung = result.get("buchung", {})
        
        # Bemerkung prüfen
        assert "Bemerkung" in buchung, "Keine Bemerkung generiert"
        assert test_case["expected_bemerkung_pattern"] in buchung["Bemerkung"], \
            f"Falsche Bemerkung: {buchung['Bemerkung']}, erwartet: {test_case['expected_bemerkung_pattern']}"
        
        # Rechnungsnummer prüfen
        assert "Rechnungsnummer" in buchung, "Keine Rechnungsnummer generiert"
        assert test_case["expected_rechnungsnummer_pattern"] in buchung["Rechnungsnummer"], \
            f"Falsche Rechnungsnummer: {buchung['Rechnungsnummer']}, erwartet: {test_case['expected_rechnungsnummer_pattern']}"
        
        # Saldo prüfen
        assert buchung["Saldo"] == test_case["expected_saldo"], \
            f"Falscher Saldo: {buchung['Saldo']}, erwartet: {test_case['expected_saldo']}"
        
        logger.info(f"Test für {test_case['name']} erfolgreich")
        logger.info(f"Generierte Bemerkung: {buchung['Bemerkung']}")
        logger.info(f"Generierte Rechnungsnummer: {buchung['Rechnungsnummer']}")
        logger.info(f"Gesetzter Saldo: {buchung['Saldo']}")
        logger.info("---")
    
    return True

def run_all_tests():
    """Führt alle Tests aus"""
    tests = [
        test_find_buchungen,
        test_upsert_buchung
    ]
    
    success = True
    for test in tests:
        try:
            test_success = test()
            if not test_success:
                success = False
        except Exception as e:
            logger.error(f"Fehler beim Test {test.__name__}: {str(e)}")
            success = False
    
    return success

if __name__ == "__main__":
    logger.info("Starte Tests für die Buchungen-API...")
    
    try:
        # Prüfen, ob der Server erreichbar ist
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            logger.error(f"Server nicht erreichbar: {response.status_code}")
            sys.exit(1)
        
        # Tests ausführen
        success = run_all_tests()
        
        if success:
            logger.info("Alle Tests erfolgreich!")
            sys.exit(0)
        else:
            logger.error("Einige Tests sind fehlgeschlagen!")
            sys.exit(1)
            
    except requests.exceptions.ConnectionError:
        logger.error(f"Verbindung zum Server unter {BASE_URL} nicht möglich")
        logger.error("Bitte stellen Sie sicher, dass der Server läuft")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        sys.exit(1)

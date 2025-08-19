#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Direkter Test der API-Endpunkte über HTTP-Anfragen.
"""

import requests
import json
import logging
import sys

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# API-Basis-URL
BASE_URL = "http://localhost:7007"

def test_health():
    """Testet den Health-Endpunkt."""
    logger.info("Teste Health-Endpunkt...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        logger.info(f"Status-Code: {response.status_code}")
        logger.info(f"Antwort: {response.text}")
        return response.status_code == 200
    except Exception as e:
        logger.error(f"Fehler beim Testen des Health-Endpunkts: {str(e)}")
        return False

def test_api_tools():
    """Testet den API-Tools-Endpunkt."""
    logger.info("Teste API-Tools-Endpunkt...")
    try:
        response = requests.get(f"{BASE_URL}/api/tools")
        logger.info(f"Status-Code: {response.status_code}")
        logger.info(f"Antwort: {response.text}")
        return response.status_code == 200
    except Exception as e:
        logger.error(f"Fehler beim Testen des API-Tools-Endpunkts: {str(e)}")
        return False

def test_list_databases():
    """Testet den List-Databases-Endpunkt."""
    logger.info("Teste List-Databases-Endpunkt...")
    try:
        response = requests.post(f"{BASE_URL}/api/list_databases")
        logger.info(f"Status-Code: {response.status_code}")
        logger.info(f"Antwort: {response.text}")
        return response.status_code == 200
    except Exception as e:
        logger.error(f"Fehler beim Testen des List-Databases-Endpunkts: {str(e)}")
        return False

def get_existing_person():
    """Findet eine existierende Person in der Datenbank."""
    logger.info("Suche nach einer existierenden Person in der Datenbank...")
    
    # Abfrage der ersten 10 Personen
    query_data = {
        "database": "SuPDatabase",
        "query": "SELECT TOP 10 Nummer, PersonenName, Personenvorname FROM Personendaten"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/execute_sql",
            json=query_data,
            headers={"Content-Type": "application/json"}
        )
        logger.info(f"Status-Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('rows') and len(data['rows']) > 0:
                # Nehme die erste Person aus der Liste
                person = data['rows'][0]
                logger.info(f"Gefundene Person: {person}")
                return person.get('Nummer')
            else:
                logger.warning("Keine Personen in der Datenbank gefunden.")
                return None
        else:
            logger.error(f"Fehler bei der Abfrage: {response.text}")
            return None
    except Exception as e:
        logger.error(f"Fehler beim Suchen einer Person: {str(e)}")
        return None

def test_upsert_data():
    """Testet den Upsert-Data-Endpunkt."""
    logger.info("Teste Upsert-Data-Endpunkt...")
    
    # Finde eine existierende Person
    person_nummer = get_existing_person()
    if not person_nummer:
        logger.error("Konnte keine existierende Person finden, überspringe Upsert-Test")
        return False
    
    logger.info(f"Verwende existierende Person mit Nummer: {person_nummer}")
    
    # Testdaten für Upsert
    data = {
        "table": "Sitze",
        "database": "SuPDatabase",
        "search_fields": {"Sitzname": f"Test Sitz {person_nummer}"},
        "update_fields": {
            "Nummer": person_nummer,
            "Anteil": 1,
            "StandortID": 4,
            "Datumvon": "2025-01-01",
            "Datumbis": "2025-12-31",
            "Sitzname": f"Test Sitz {person_nummer}"
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/upsert_data",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        logger.info(f"Status-Code: {response.status_code}")
        logger.info(f"Antwort: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success', False):
                logger.info(f"Upsert erfolgreich: {result}")
                return True
            else:
                logger.error(f"Upsert fehlgeschlagen: {result}")
                return False
        else:
            logger.error(f"HTTP-Fehler: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"Fehler beim Testen des Upsert-Data-Endpunkts: {str(e)}")
        return False

def main():
    """Führt alle Tests durch."""
    # Teste alle Endpunkte
    results = {
        "health": test_health(),
        "api_tools": test_api_tools(),
        "list_databases": test_list_databases(),
        "upsert_data": test_upsert_data()
    }
    
    # Zeige Ergebnisse
    logger.info("\n=== Testergebnisse ===")
    for test_name, result in results.items():
        logger.info(f"{test_name}: {'ERFOLGREICH' if result else 'FEHLGESCHLAGEN'}")
    
    if all(results.values()):
        logger.info("Alle Tests erfolgreich!")
        sys.exit(0)
    else:
        logger.error("Einige Tests sind fehlgeschlagen!")
        sys.exit(1)

if __name__ == "__main__":
    sys.exit(main())

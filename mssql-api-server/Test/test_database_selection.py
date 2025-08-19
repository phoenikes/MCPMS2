"""
Test für die Datenbankauswahl-Funktionalität

Dieses Skript testet die neuen Endpunkte für die Datenbankauswahl.
"""
import os
import sys
import json
import logging
import requests
from datetime import datetime

# Projektpfad zum Systempfad hinzufügen
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Logger konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# API-Basis-URL
BASE_URL = "http://localhost:7007"

def test_list_databases():
    """Testet den Endpunkt zum Auflisten aller Datenbanken"""
    url = f"{BASE_URL}/api/list_databases"
    logger.info(f"Teste Endpunkt: {url}")
    
    response = requests.get(url)
    response.raise_for_status()
    
    result = response.json()
    logger.info(f"Gefundene Datenbanken: {len(result.get('databases', []))}")
    
    # Zeige die ersten 5 Datenbanken an
    for i, db in enumerate(result.get('databases', [])[:5], 1):
        logger.info(f"  {i}. {db.get('name', 'Unbekannt')}")
    
    return result.get('databases', [])

def test_change_database(database_name):
    """Testet den Endpunkt zum Wechseln der Datenbank"""
    url = f"{BASE_URL}/api/change_database"
    logger.info(f"Teste Endpunkt: {url} mit Datenbank: {database_name}")
    
    payload = {"database": database_name}
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    result = response.json()
    logger.info(f"Ergebnis: {result}")
    
    return result

def test_execute_sql_with_database(query, database=None):
    """Testet den Endpunkt zum Ausführen von SQL mit Datenbankauswahl"""
    url = f"{BASE_URL}/api/execute_sql"
    
    payload = {
        "query": query
    }
    
    if database:
        payload["database"] = database
        logger.info(f"Teste Endpunkt: {url} mit Datenbank: {database}")
    else:
        logger.info(f"Teste Endpunkt: {url} mit aktueller Datenbank")
    
    logger.info(f"SQL-Abfrage: {query}")
    
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    result = response.json()
    
    if result.get('success'):
        row_count = result.get('rowCount', 0)
        logger.info(f"Abfrage erfolgreich: {row_count} Zeilen gefunden")
        
        # Zeige die ersten 5 Zeilen an
        rows = result.get('rows', [])
        for i, row in enumerate(rows[:5], 1):
            logger.info(f"  Zeile {i}: {row}")
    else:
        logger.error(f"Fehler bei der Abfrage: {result.get('error', 'Unbekannter Fehler')}")
    
    return result

def test_tools_execute_sql(query, database=None):
    """Testet den Endpunkt /tools/execute_sql für externe Aufrufe"""
    url = f"{BASE_URL}/tools/execute_sql"
    
    payload = {
        "sql": query
    }
    
    if database:
        payload["database"] = database
        logger.info(f"Teste Endpunkt: {url} mit Datenbank: {database}")
    else:
        logger.info(f"Teste Endpunkt: {url} mit aktueller Datenbank")
    
    logger.info(f"SQL-Abfrage: {query}")
    
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    result = response.json()
    
    # Extrahiere das eigentliche Ergebnis aus dem MCP-Format
    if "content" in result and len(result["content"]) > 0:
        content_text = result["content"][0].get("text", "{}")
        result_data = json.loads(content_text)
        
        if result_data.get('success'):
            row_count = result_data.get('rowCount', 0)
            logger.info(f"Abfrage erfolgreich: {row_count} Zeilen gefunden")
            
            # Zeige die ersten 5 Zeilen an
            rows = result_data.get('rows', [])
            for i, row in enumerate(rows[:5], 1):
                logger.info(f"  Zeile {i}: {row}")
        else:
            logger.error(f"Fehler bei der Abfrage: {result_data.get('error', 'Unbekannter Fehler')}")
        
        return result_data
    
    logger.error("Unerwartetes Antwortformat")
    return {"error": "Unerwartetes Antwortformat", "success": False}

def main():
    """Hauptfunktion"""
    logger.info("=== Test der Datenbankauswahl-Funktionalität ===")
    
    try:
        # 1. Liste alle Datenbanken auf
        logger.info("\n1. Teste Auflisten aller Datenbanken")
        databases = test_list_databases()
        
        if not databases:
            logger.error("Keine Datenbanken gefunden!")
            return
        
        # 2. Wähle eine Testdatenbank aus (nicht die aktuelle)
        current_db = None
        test_db = None
        
        # Führe eine Abfrage aus, um die aktuelle Datenbank zu ermitteln
        result = test_execute_sql_with_database("SELECT DB_NAME() as current_db")
        if result.get('success') and result.get('rows'):
            current_db = result['rows'][0].get('current_db')
            logger.info(f"Aktuelle Datenbank: {current_db}")
        
        # Wähle eine andere Datenbank für Tests
        for db in databases:
            db_name = db.get('name')
            if db_name and db_name != current_db:
                test_db = db_name
                break
        
        if not test_db:
            logger.error("Keine geeignete Testdatenbank gefunden!")
            return
        
        logger.info(f"Verwende Testdatenbank: {test_db}")
        
        # 3. Wechsle die Datenbank
        logger.info(f"\n2. Teste Wechseln der Datenbank zu {test_db}")
        result = test_change_database(test_db)
        
        # 4. Führe eine Abfrage in der neuen Datenbank aus
        logger.info("\n3. Teste SQL-Ausführung in der neuen Datenbank")
        test_execute_sql_with_database("SELECT DB_NAME() as current_db")
        
        # 5. Führe eine Abfrage mit expliziter Datenbankangabe aus
        logger.info(f"\n4. Teste SQL-Ausführung mit expliziter Datenbankangabe ({current_db})")
        test_execute_sql_with_database("SELECT DB_NAME() as current_db", current_db)
        
        # 6. Teste den /tools/execute_sql Endpunkt
        logger.info("\n5. Teste /tools/execute_sql Endpunkt")
        test_tools_execute_sql("SELECT DB_NAME() as current_db")
        
        # 7. Teste den /tools/execute_sql Endpunkt mit Datenbankangabe
        logger.info(f"\n6. Teste /tools/execute_sql Endpunkt mit Datenbankangabe ({current_db})")
        test_tools_execute_sql("SELECT DB_NAME() as current_db", current_db)
        
        logger.info("\n=== Test abgeschlossen ===")
        
    except Exception as e:
        logger.error(f"Fehler beim Testen: {str(e)}")

if __name__ == "__main__":
    main()

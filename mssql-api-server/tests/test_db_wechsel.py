"""
Test für den korrekten Datenbankwechsel zwischen SQLHK und SuPDatabase
"""
import requests
import logging
import json
import time

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Basis-URL für die API
BASE_URL = "http://localhost:7007"

def test_datenbankwechsel():
    """
    Testet den korrekten Datenbankwechsel zwischen SQLHK und SuPDatabase.
    
    1. Ruft zuerst die aktuelle Datenbank ab (sollte SuPDatabase sein)
    2. Führt eine Untersuchung-Abfrage durch (wechselt zu SQLHK)
    3. Prüft, ob die Datenbank wieder zurück zu SuPDatabase gewechselt hat
    4. Führt einen Untersuchung-Upsert durch (wechselt zu SQLHK)
    5. Prüft, ob die Datenbank wieder zurück zu SuPDatabase gewechselt hat
    """
    logger.info("=== Test des Datenbankwechsels zwischen SQLHK und SuPDatabase ===")
    
    # 1. Aktuelle Datenbank abfragen
    try:
        logger.info("1. Prüfe aktuelle Datenbank...")
        response = requests.post(f"{BASE_URL}/tools/execute_sql", json={
            "sql": "SELECT DB_NAME() as current_db"
        })
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Antwort: {result}")
            
            # MCP-Format parsen
            if 'content' in result and len(result['content']) > 0:
                content_text = result['content'][0].get('text', '{}')
                inner_result = json.loads(content_text)
                
                if inner_result.get("success"):
                    if inner_result.get("rows") and len(inner_result.get("rows")) > 0:
                        current_db = inner_result.get("rows")[0].get("current_db")
                        logger.info(f"Aktuelle Datenbank: {current_db}")
                        assert current_db == "SuPDatabase", f"Erwartete SuPDatabase, erhielt {current_db}"
                    else:
                        logger.error("Keine Zeilen in der Antwort")
                        assert False, "Keine Zeilen in der Antwort"
                else:
                    logger.error(f"Fehler bei der Datenbankabfrage: {inner_result.get('error')}")
                    assert False, "Datenbankabfrage fehlgeschlagen"
            else:
                logger.error(f"Unerwartetes Antwortformat: {result}")
                assert False, "Unerwartetes Antwortformat"
        else:
            logger.error(f"Fehler bei der Anfrage: Status {response.status_code}")
            assert False, f"Anfrage fehlgeschlagen mit Status {response.status_code}"
    except Exception as e:
        logger.error(f"Fehler bei der Datenbankabfrage: {str(e)}")
        assert False, f"Unerwarteter Fehler: {str(e)}"
    
    # 2. Untersuchung-Abfrage durchführen (wechselt zu SQLHK)
    try:
        logger.info("2. Führe Untersuchung-Abfrage durch (wechselt zu SQLHK)...")
        response = requests.get(f"{BASE_URL}/api/untersuchung")
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Untersuchung-Abfrage erfolgreich: {len(result.get('data', []))} Ergebnisse")
        else:
            logger.error(f"Fehler bei der Untersuchung-Abfrage: Status {response.status_code}")
            assert False, f"Untersuchung-Abfrage fehlgeschlagen mit Status {response.status_code}"
    except Exception as e:
        logger.error(f"Fehler bei der Untersuchung-Abfrage: {str(e)}")
        assert False, f"Unerwarteter Fehler: {str(e)}"
    
    # 3. Prüfen, ob die Datenbank wieder zurück zu SuPDatabase gewechselt hat
    time.sleep(1)  # Kurz warten, um sicherzustellen, dass der Wechsel abgeschlossen ist
    try:
        logger.info("3. Prüfe, ob die Datenbank wieder zurück zu SuPDatabase gewechselt hat...")
        response = requests.post(f"{BASE_URL}/tools/execute_sql", json={
            "sql": "SELECT DB_NAME() as current_db"
        })
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Antwort: {result}")
            
            # MCP-Format parsen
            if 'content' in result and len(result['content']) > 0:
                content_text = result['content'][0].get('text', '{}')
                inner_result = json.loads(content_text)
                
                if inner_result.get("success"):
                    if inner_result.get("rows") and len(inner_result.get("rows")) > 0:
                        current_db = inner_result.get("rows")[0].get("current_db")
                        logger.info(f"Aktuelle Datenbank nach Untersuchung-Abfrage: {current_db}")
                        assert current_db == "SuPDatabase", f"Erwartete SuPDatabase, erhielt {current_db}"
                    else:
                        logger.error("Keine Zeilen in der Antwort")
                        assert False, "Keine Zeilen in der Antwort"
                else:
                    logger.error(f"Fehler bei der Datenbankabfrage: {inner_result.get('error')}")
                    assert False, "Datenbankabfrage fehlgeschlagen"
            else:
                logger.error(f"Unerwartetes Antwortformat: {result}")
                assert False, "Unerwartetes Antwortformat"
        else:
            logger.error(f"Fehler bei der Anfrage: Status {response.status_code}")
            assert False, f"Anfrage fehlgeschlagen mit Status {response.status_code}"
    except Exception as e:
        logger.error(f"Fehler bei der Datenbankabfrage: {str(e)}")
        assert False, f"Unerwarteter Fehler: {str(e)}"
    
    # 4. Untersuchung-Upsert durchführen (wechselt zu SQLHK)
    try:
        logger.info("4. Führe Untersuchung-Upsert durch (wechselt zu SQLHK)...")
        test_data = {
            "Datum": "01.08.2025",
            "PatientID": 99999,
            "HerzkatheterID": 1,
            "UntersucherAbrechnungID": 1,
            "UntersuchungartID": 1
        }
        
        response = requests.post(f"{BASE_URL}/api/untersuchung/upsert", json=test_data)
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Untersuchung-Upsert erfolgreich: Operation '{result.get('operation')}'")
            assert result.get("success") == True, "Upsert war nicht erfolgreich"
        else:
            logger.error(f"Fehler beim Untersuchung-Upsert: Status {response.status_code}")
            assert False, f"Untersuchung-Upsert fehlgeschlagen mit Status {response.status_code}"
    except Exception as e:
        logger.error(f"Fehler beim Untersuchung-Upsert: {str(e)}")
        assert False, f"Unerwarteter Fehler: {str(e)}"
    
    # 5. Prüfen, ob die Datenbank wieder zurück zu SuPDatabase gewechselt hat
    time.sleep(1)  # Kurz warten, um sicherzustellen, dass der Wechsel abgeschlossen ist
    try:
        logger.info("5. Prüfe, ob die Datenbank wieder zurück zu SuPDatabase gewechselt hat...")
        response = requests.post(f"{BASE_URL}/tools/execute_sql", json={
            "sql": "SELECT DB_NAME() as current_db"
        })
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Antwort: {result}")
            
            # MCP-Format parsen
            if 'content' in result and len(result['content']) > 0:
                content_text = result['content'][0].get('text', '{}')
                inner_result = json.loads(content_text)
                
                if inner_result.get("success"):
                    if inner_result.get("rows") and len(inner_result.get("rows")) > 0:
                        current_db = inner_result.get("rows")[0].get("current_db")
                        logger.info(f"Aktuelle Datenbank nach Untersuchung-Upsert: {current_db}")
                        assert current_db == "SuPDatabase", f"Erwartete SuPDatabase, erhielt {current_db}"
                    else:
                        logger.error("Keine Zeilen in der Antwort")
                        assert False, "Keine Zeilen in der Antwort"
                else:
                    logger.error(f"Fehler bei der Datenbankabfrage: {inner_result.get('error')}")
                    assert False, "Datenbankabfrage fehlgeschlagen"
            else:
                logger.error(f"Unerwartetes Antwortformat: {result}")
                assert False, "Unerwartetes Antwortformat"
        else:
            logger.error(f"Fehler bei der Anfrage: Status {response.status_code}")
            assert False, f"Anfrage fehlgeschlagen mit Status {response.status_code}"
    except Exception as e:
        logger.error(f"Fehler bei der Datenbankabfrage: {str(e)}")
        assert False, f"Unerwarteter Fehler: {str(e)}"
    
    logger.info("=== Test des Datenbankwechsels erfolgreich abgeschlossen ===")

if __name__ == "__main__":
    test_datenbankwechsel()

"""
Test für die Client-Funktion execute_sql

Dieses Skript testet die execute_sql-Funktion, die in anderen Programmen verwendet wird,
um sicherzustellen, dass sie mit der neuen API-Implementierung kompatibel ist.
"""
import requests
import json
import logging
from typing import Dict, Any, Optional

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def execute_sql(query: str, database: str = "SQLHK") -> Dict[str, Any]:
    """
    Führt eine SQL-Abfrage auf dem MCP SQL Server aus.
    
    Args:
        query: SQL-Abfrage
        database: Name der Datenbank
            
    Returns:
        Ergebnis der Abfrage als Dictionary
    """
    try:
        url = "http://localhost:7007/tools/execute_sql"
        payload = {
            "sql": query,
            "database": database
        }
        headers = {"Content-Type": "application/json"}
        
        logger.info(f"Sende Anfrage an {url}")
        logger.info(f"SQL-Abfrage: {query}")
        logger.info(f"Datenbank: {database}")
        
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        # Extrahiere das eigentliche Ergebnis aus dem MCP-Format
        if "content" in result and len(result["content"]) > 0:
            content_text = result["content"][0].get("text", "{}")
            return json.loads(content_text)
        
        return {"error": "Unerwartetes Antwortformat", "success": False}
        
    except requests.RequestException as e:
        error_msg = f"API-Kommunikationsfehler: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg, "success": False}
    except json.JSONDecodeError as e:
        error_msg = f"JSON-Dekodierungsfehler: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg, "success": False}
    except Exception as e:
        error_msg = f"Unerwarteter Fehler: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg, "success": False}

def test_execute_sql_function():
    """
    Testet die execute_sql-Funktion mit verschiedenen Abfragen und Datenbanken.
    """
    logger.info("=== Test der execute_sql-Funktion ===")
    
    # Test 1: Einfache Abfrage in der Standarddatenbank
    logger.info("\n1. Teste einfache Abfrage in der Standarddatenbank")
    result1 = execute_sql("SELECT @@VERSION as version")
    if result1.get("success"):
        logger.info(f"Abfrage erfolgreich: {result1.get('rowCount', 0)} Zeilen gefunden")
        if result1.get("rows"):
            logger.info(f"SQL Server Version: {result1['rows'][0].get('version')}")
    else:
        logger.error(f"Fehler: {result1.get('error')}")
    
    # Test 2: Abfrage mit expliziter Datenbankangabe
    logger.info("\n2. Teste Abfrage mit expliziter Datenbankangabe (master)")
    result2 = execute_sql("SELECT DB_NAME() as current_db", "master")
    if result2.get("success"):
        logger.info(f"Abfrage erfolgreich: {result2.get('rowCount', 0)} Zeilen gefunden")
        if result2.get("rows"):
            current_db = result2['rows'][0].get('current_db')
            logger.info(f"Aktuelle Datenbank: {current_db}")
            if current_db == "master":
                logger.info("Datenbankwechsel erfolgreich!")
            else:
                logger.error(f"Datenbankwechsel fehlgeschlagen: {current_db} statt master")
    else:
        logger.error(f"Fehler: {result2.get('error')}")
    
    # Test 3: Ungültige Abfrage
    logger.info("\n3. Teste ungültige Abfrage")
    result3 = execute_sql("SELECT * FROM nicht_existierende_tabelle")
    if not result3.get("success"):
        logger.info(f"Erwarteter Fehler: {result3.get('error')}")
    else:
        logger.error("Unerwarteter Erfolg bei ungültiger Abfrage")
    
    logger.info("\n=== Test abgeschlossen ===")

if __name__ == "__main__":
    test_execute_sql_function()

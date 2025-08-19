"""
Test für die Abfrage der Personendaten-Tabelle in der SuPDatabase
"""
import requests
import json
import logging
from typing import Dict, Any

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

def test_personendaten():
    """
    Testet die Abfrage der Personendaten-Tabelle in der SuPDatabase
    """
    logger.info("=== Test der Personendaten-Abfrage ===")
    
    query = "SELECT * FROM Personendaten"
    database = "SuPDatabase"
    
    logger.info(f"Führe Abfrage aus: {query}")
    logger.info(f"Datenbank: {database}")
    
    result = execute_sql(query, database)
    
    if result.get("success"):
        row_count = result.get("rowCount", 0)
        logger.info(f"Abfrage erfolgreich: {row_count} Zeilen gefunden")
        
        # Zeige die Spalten an
        if "columns" in result:
            logger.info("Spalten:")
            for col in result["columns"]:
                logger.info(f"  - {col}")
        
        # Zeige die ersten 5 Zeilen an (oder alle, wenn weniger als 5)
        if "rows" in result and result["rows"]:
            max_rows = min(5, row_count)
            logger.info(f"\nErste {max_rows} Personendaten:")
            
            for i, person in enumerate(result["rows"][:max_rows], 1):
                logger.info(f"\nPerson {i}:")
                for key, value in person.items():
                    logger.info(f"  {key}: {value}")
        else:
            logger.info("Keine Daten gefunden.")
    else:
        logger.error(f"Fehler: {result.get('error')}")
    
    logger.info("\n=== Test abgeschlossen ===")

if __name__ == "__main__":
    test_personendaten()

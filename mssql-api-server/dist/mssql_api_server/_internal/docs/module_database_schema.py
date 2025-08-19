"""
Dokumentation für die Datenbankschema-API

Diese Datei enthält Beispiele für die Verwendung der Datenbankschema-API,
die eine vollständige Analyse der Struktur einer MS SQL Server-Datenbank ermöglicht.

Die API gibt Informationen über Tabellen, Felder, Datentypen, Primärschlüssel,
Fremdschlüssel, Identity-Spalten sowie Pflicht- und Kann-Felder zurück.
"""
import requests
import json
import logging
from typing import Dict, Any, List, Optional

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Konfiguration
BASE_URL = "http://localhost:7007"

def analyze_database_schema(database_name: str, table_name: str = None) -> Dict[str, Any]:
    """
    Analysiert die Struktur einer Datenbank oder einer einzelnen Tabelle
    
    Args:
        database_name: Name der zu analysierenden Datenbank
        table_name: Optional, Name einer spezifischen Tabelle, die analysiert werden soll
        
    Returns:
        Dictionary mit Informationen über Tabellen, Felder, Datentypen und Beziehungen
    """
    url = f"{BASE_URL}/api/schema/analyze"
    payload = {"database": database_name}
    
    # Wenn eine spezifische Tabelle angegeben wurde, füge sie zum Payload hinzu
    if table_name:
        payload["table"] = table_name
        
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("success"):
            return result
        else:
            logger.error(f"API-Fehler: {result.get('error')}")
            return {"success": False, "error": result.get("error")}
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return {"success": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return {"success": False, "error": str(e)}

def get_tables_overview(database_name: str) -> List[Dict[str, Any]]:
    """
    Ruft eine Übersicht aller Tabellen in einer Datenbank ab
    
    Args:
        database_name: Name der Datenbank
        
    Returns:
        Liste von Tabellen mit Basisinformationen
    """
    url = f"{BASE_URL}/api/schema/tables"
    payload = {"database": database_name}
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("success"):
            return result.get("tables", [])
        else:
            logger.error(f"API-Fehler: {result.get('error')}")
            return []
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return []
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return []

def get_table_details(database_name: str, table_name: str) -> Optional[Dict[str, Any]]:
    """
    Ruft detaillierte Informationen zu einer Tabelle ab
    
    Args:
        database_name: Name der Datenbank
        table_name: Name der Tabelle
        
    Returns:
        Dictionary mit detaillierten Informationen zur Tabelle oder None bei Fehler
    """
    url = f"{BASE_URL}/api/schema/table/{table_name}"
    payload = {"database": database_name}
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("success"):
            return result.get("table")
        else:
            logger.error(f"API-Fehler: {result.get('error')}")
            return None
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return None

def analyze_database_schema_mcp(database_name: str, table_name: str = None) -> Dict[str, Any]:
    """
    Analysiert die Struktur einer Datenbank oder einer einzelnen Tabelle im MCP-Format
    
    Args:
        database_name: Name der zu analysierenden Datenbank
        table_name: Optional, Name einer spezifischen Tabelle, die analysiert werden soll
        
    Returns:
        Dictionary mit Informationen über Tabellen, Felder, Datentypen und Beziehungen im MCP-Format
    """
    url = f"{BASE_URL}/api/schema/mcp/analyze"
    payload = {"database": database_name}
    
    # Wenn eine spezifische Tabelle angegeben wurde, füge sie zum Payload hinzu
    if table_name:
        payload["table"] = table_name
        
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        # Überprüfen, ob die Antwort im MCP-Format ist
        if "content" in result and len(result.get("content", [])) > 0:
            # Extrahiere das eigentliche Ergebnis aus dem MCP-Format
            content_text = result["content"][0].get("text", "{}")
            try:
                result_data = json.loads(content_text)
                return result_data
            except json.JSONDecodeError:
                logger.error("Fehler beim Dekodieren des JSON-Strings aus dem MCP-Format")
                return {"success": False, "error": "JSON-Dekodierungsfehler"}
        else:
            logger.error("Unerwartetes Antwortformat")
            return {"success": False, "error": "Unerwartetes Antwortformat"}
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return {"success": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return {"success": False, "error": str(e)}

def print_table_relationships(database_name: str) -> None:
    """
    Gibt alle Tabellenbeziehungen in einer Datenbank aus
    
    Args:
        database_name: Name der Datenbank
    """
    schema = analyze_database_schema(database_name)
    
    if not schema.get("success"):
        logger.error(f"Fehler beim Abrufen des Datenbankschemas: {schema.get('error')}")
        return
    
    tables = schema.get("schema", {}).get("tables", [])
    
    logger.info(f"=== Tabellenbeziehungen in {database_name} ===")
    
    for table in tables:
        table_name = table["name"]
        foreign_keys = table.get("foreign_keys", [])
        
        if foreign_keys:
            logger.info(f"\nTabelle: {table_name}")
            logger.info("Beziehungen:")
            
            for fk in foreign_keys:
                logger.info(f"  {fk['COLUMN_NAME']} -> {fk['REFERENCED_TABLE_NAME']}.{fk['REFERENCED_COLUMN_NAME']}")

def print_required_fields(database_name: str, table_name: str) -> None:
    """
    Gibt alle Pflicht- und Kann-Felder einer Tabelle aus
    
    Args:
        database_name: Name der Datenbank
        table_name: Name der Tabelle
    """
    table_info = get_table_details(database_name, table_name)
    
    if not table_info:
        logger.error(f"Fehler beim Abrufen der Tabellendetails für {table_name}")
        return
    
    columns = table_info.get("columns", [])
    
    required_fields = []
    optional_fields = []
    
    for column in columns:
        if not column["IS_NULLABLE"]:
            required_fields.append(column["COLUMN_NAME"])
        else:
            optional_fields.append(column["COLUMN_NAME"])
    
    logger.info(f"=== Felder in Tabelle {table_name} ===")
    logger.info("\nPflichtfelder:")
    for field in required_fields:
        logger.info(f"  - {field}")
    
    logger.info("\nOptionale Felder:")
    for field in optional_fields:
        logger.info(f"  - {field}")

def export_schema_to_json(database_name: str, output_file: str) -> None:
    """
    Exportiert das vollständige Datenbankschema in eine JSON-Datei
    
    Args:
        database_name: Name der Datenbank
        output_file: Pfad zur Ausgabedatei
    """
    schema = analyze_database_schema(database_name)
    
    if not schema.get("success"):
        logger.error(f"Fehler beim Abrufen des Datenbankschemas: {schema.get('error')}")
        return
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(schema, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Datenbankschema erfolgreich in {output_file} exportiert")
    except Exception as e:
        logger.error(f"Fehler beim Exportieren des Schemas: {str(e)}")

# Beispiele für die Verwendung der API
if __name__ == "__main__":
    # Beispiel 1: Vollständige Analyse einer Datenbank
    database_name = "SuPDatabase"
    logger.info(f"Beispiel 1: Vollständige Analyse der Datenbank {database_name}")
    
    schema = analyze_database_schema(database_name)
    if schema.get("success"):
        tables = schema.get("schema", {}).get("tables", [])
        logger.info(f"Analyse erfolgreich: {len(tables)} Tabellen gefunden")
    
    # Beispiel 2: Tabellenübersicht abrufen
    logger.info(f"\nBeispiel 2: Tabellenübersicht für {database_name}")
    
    tables = get_tables_overview(database_name)
    logger.info(f"{len(tables)} Tabellen gefunden")
    
    if tables:
        # Erste Tabelle für weitere Beispiele verwenden
        first_table = tables[0]["name"]
        
        # Beispiel 3: Tabellendetails abrufen
        logger.info(f"\nBeispiel 3: Details für Tabelle {first_table}")
        
        table_info = get_table_details(database_name, first_table)
        if table_info:
            logger.info(f"Tabelle {first_table} hat {len(table_info.get('columns', []))} Spalten")
        
        # Beispiel 4: Pflicht- und Kann-Felder ausgeben
        logger.info(f"\nBeispiel 4: Pflicht- und Kann-Felder für {first_table}")
        print_required_fields(database_name, first_table)
    
    # Beispiel 5: Tabellenbeziehungen ausgeben
    logger.info(f"\nBeispiel 5: Tabellenbeziehungen in {database_name}")
    print_table_relationships(database_name)
    
    # Beispiel 6: Analyse einer einzelnen Tabelle
    logger.info(f"\nBeispiel 6: Analyse einer einzelnen Tabelle")
    if tables and len(tables) > 0:
        single_table_name = tables[0]["name"]
        logger.info(f"Analysiere nur die Tabelle {single_table_name}")
        
        # Zeitmessung starten
        import time
        start_time = time.time()
        
        # Einzeltabellen-Analyse durchführen
        single_table_schema = analyze_database_schema(database_name, single_table_name)
        
        # Zeitmessung beenden
        single_table_time = time.time() - start_time
        
        if single_table_schema.get("success"):
            table_info = single_table_schema.get("schema", {}).get("tables", [])[0]
            logger.info(f"Einzeltabellen-Analyse erfolgreich: Tabelle {table_info.get('name')} mit {len(table_info.get('columns', []))} Spalten")
            logger.info(f"Dauer der Einzeltabellen-Analyse: {single_table_time:.2f} Sekunden")
            
            # Vergleich mit vollständiger Analyse
            logger.info(f"Zum Vergleich: Vollständige Analyse der Datenbank {database_name}")
            start_time = time.time()
            full_schema = analyze_database_schema(database_name)
            full_time = time.time() - start_time
            
            if full_schema.get("success"):
                logger.info(f"Dauer der vollständigen Analyse: {full_time:.2f} Sekunden")
                logger.info(f"Geschwindigkeitsvorteil: {full_time/single_table_time:.2f}x schneller")
    
    # Beispiel 7: Einzeltabellen-Analyse im MCP-Format
    logger.info(f"\nBeispiel 7: Einzeltabellen-Analyse im MCP-Format")
    if tables and len(tables) > 0:
        single_table_name = tables[0]["name"]
        mcp_schema = analyze_database_schema_mcp(database_name, single_table_name)
        if mcp_schema:
            logger.info(f"MCP-Format für Tabelle {single_table_name} erfolgreich abgerufen")
    
    # Beispiel 8: Schema in JSON-Datei exportieren
    logger.info(f"\nBeispiel 8: Schema in JSON-Datei exportieren")
    export_schema_to_json(database_name, f"{database_name}_schema.json")

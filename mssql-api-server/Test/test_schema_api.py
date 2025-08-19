"""
Test für die Datenbankschema-API

Dieses Skript testet die neue API zur Analyse der Datenbankstruktur.
"""
import requests
import json
import logging
import sys
from typing import Dict, Any

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Konfiguration
BASE_URL = "http://localhost:7007"
DATABASE = "SuPDatabase"  # Zu testende Datenbank

def test_analyze_database():
    """
    Testet den /api/schema/analyze Endpunkt
    """
    logger.info(f"=== Test der Datenbankschema-Analyse für {DATABASE} ===")
    
    url = f"{BASE_URL}/api/schema/analyze"
    payload = {"database": DATABASE}
    headers = {"Content-Type": "application/json"}
    
    try:
        logger.info(f"Sende Anfrage an {url}")
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("success"):
            schema = result.get("schema", {})
            tables = schema.get("tables", [])
            
            logger.info(f"Analyse erfolgreich: {len(tables)} Tabellen gefunden")
            
            # Zeige die ersten 5 Tabellen an
            for i, table in enumerate(tables[:5], 1):
                logger.info(f"\nTabelle {i}: {table['name']}")
                logger.info(f"  Schema: {table['schema']}")
                logger.info(f"  Typ: {table['type']}")
                logger.info(f"  Spalten: {len(table['columns'])}")
                
                # Primärschlüssel
                if table['primary_keys']:
                    pk_columns = [pk['COLUMN_NAME'] for pk in table['primary_keys']]
                    logger.info(f"  Primärschlüssel: {', '.join(pk_columns)}")
                else:
                    logger.info("  Kein Primärschlüssel definiert")
                
                # Fremdschlüssel
                if table['foreign_keys']:
                    logger.info(f"  Fremdschlüssel:")
                    for fk in table['foreign_keys'][:3]:  # Zeige max. 3 Fremdschlüssel
                        logger.info(f"    {fk['COLUMN_NAME']} -> {fk['REFERENCED_TABLE_NAME']}.{fk['REFERENCED_COLUMN_NAME']}")
                    
                    if len(table['foreign_keys']) > 3:
                        logger.info(f"    ... und {len(table['foreign_keys']) - 3} weitere")
                else:
                    logger.info("  Keine Fremdschlüssel definiert")
                
                # Identity-Spalten
                if table['identity_columns']:
                    identity_columns = [ic['COLUMN_NAME'] for ic in table['identity_columns']]
                    logger.info(f"  Identity-Spalten: {', '.join(identity_columns)}")
                else:
                    logger.info("  Keine Identity-Spalten definiert")
            
            if len(tables) > 5:
                logger.info(f"\n... und {len(tables) - 5} weitere Tabellen")
            
            return True
        else:
            logger.error(f"Fehler: {result.get('error')}")
            return False
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return False

def test_get_tables_with_details():
    """
    Testet den /api/schema/tables Endpunkt
    """
    logger.info(f"\n=== Test der Tabellenliste mit Details für {DATABASE} ===")
    
    url = f"{BASE_URL}/api/schema/tables"
    payload = {"database": DATABASE}
    headers = {"Content-Type": "application/json"}
    
    try:
        logger.info(f"Sende Anfrage an {url}")
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("success"):
            tables = result.get("tables", [])
            
            logger.info(f"Abfrage erfolgreich: {len(tables)} Tabellen gefunden")
            
            # Zeige die ersten 5 Tabellen an
            for i, table in enumerate(tables[:5], 1):
                logger.info(f"\nTabelle {i}: {table['name']}")
                logger.info(f"  Schema: {table['schema']}")
                logger.info(f"  Spalten: {table['column_count']}")
                logger.info(f"  Primärschlüssel: {', '.join(table['primary_keys']) if table['primary_keys'] else 'Keine'}")
                logger.info(f"  Fremdschlüssel: {table['foreign_keys_count']}")
                logger.info(f"  Identity-Spalten: {', '.join(table['identity_columns']) if table['identity_columns'] else 'Keine'}")
                logger.info(f"  Pflichtfelder: {table['required_columns_count']}")
                logger.info(f"  Optionale Felder: {table['optional_columns_count']}")
            
            if len(tables) > 5:
                logger.info(f"\n... und {len(tables) - 5} weitere Tabellen")
            
            return True
        else:
            logger.error(f"Fehler: {result.get('error')}")
            return False
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return False

def test_get_table_details():
    """
    Testet den /api/schema/table/<table_name> Endpunkt
    """
    # Zuerst Tabellenliste abrufen, um eine gültige Tabelle zu finden
    url = f"{BASE_URL}/api/schema/tables"
    payload = {"database": DATABASE}
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        
        if not result.get("success") or not result.get("tables"):
            logger.error("Keine Tabellen gefunden")
            return False
        
        # Erste Tabelle verwenden
        table_name = result["tables"][0]["name"]
        
        logger.info(f"\n=== Test der Tabellendetails für {table_name} in {DATABASE} ===")
        
        url = f"{BASE_URL}/api/schema/table/{table_name}"
        
        logger.info(f"Sende Anfrage an {url}")
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("success"):
            table = result.get("table", {})
            
            logger.info(f"Abfrage erfolgreich: Details für Tabelle {table['name']}")
            
            # Tabelleninformationen anzeigen
            logger.info(f"  Schema: {table['schema']}")
            logger.info(f"  Typ: {table['type']}")
            
            # Spalten
            logger.info(f"\n  Spalten ({len(table['columns'])}):")
            for i, column in enumerate(table['columns'][:5], 1):
                logger.info(f"    {i}. {column['COLUMN_NAME']} ({column['DATA_TYPE']})")
                logger.info(f"       Nullable: {'Ja' if column['IS_NULLABLE'] else 'Nein'}")
                if column['COLUMN_DEFAULT']:
                    logger.info(f"       Default: {column['COLUMN_DEFAULT']}")
            
            if len(table['columns']) > 5:
                logger.info(f"    ... und {len(table['columns']) - 5} weitere Spalten")
            
            # Primärschlüssel
            if table['primary_keys']:
                logger.info(f"\n  Primärschlüssel:")
                for pk in table['primary_keys']:
                    logger.info(f"    {pk['COLUMN_NAME']} (Position: {pk['ORDINAL_POSITION']})")
            else:
                logger.info("\n  Kein Primärschlüssel definiert")
            
            # Fremdschlüssel
            if table['foreign_keys']:
                logger.info(f"\n  Fremdschlüssel:")
                for fk in table['foreign_keys']:
                    logger.info(f"    {fk['COLUMN_NAME']} -> {fk['REFERENCED_TABLE_NAME']}.{fk['REFERENCED_COLUMN_NAME']}")
            else:
                logger.info("\n  Keine Fremdschlüssel definiert")
            
            # Identity-Spalten
            if table['identity_columns']:
                logger.info(f"\n  Identity-Spalten:")
                for ic in table['identity_columns']:
                    logger.info(f"    {ic['COLUMN_NAME']} (Typ: {ic.get('DATA_TYPE', 'unbekannt')})")
            else:
                logger.info("\n  Keine Identity-Spalten definiert")
            
            return True
        else:
            logger.error(f"Fehler: {result.get('error')}")
            return False
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return False

def test_mcp_analyze_database():
    """
    Testet den /api/schema/mcp/analyze Endpunkt
    """
    logger.info(f"\n=== Test der MCP-Format Datenbankschema-Analyse für {DATABASE} ===")
    
    url = f"{BASE_URL}/api/schema/mcp/analyze"
    payload = {"database": DATABASE}
    headers = {"Content-Type": "application/json"}
    
    try:
        logger.info(f"Sende Anfrage an {url}")
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        # Überprüfen, ob die Antwort im MCP-Format ist
        if "content" in result and len(result.get("content", [])) > 0:
            # Extrahiere das eigentliche Ergebnis aus dem MCP-Format
            content_text = result["content"][0].get("text", "{}")
            try:
                result_data = json.loads(content_text)
                
                if result_data.get("success"):
                    schema = result_data.get("schema", {})
                    tables = schema.get("tables", [])
                    
                    logger.info(f"Analyse erfolgreich: {len(tables)} Tabellen gefunden")
                    logger.info("MCP-Format korrekt")
                    
                    return True
                else:
                    logger.error(f"Fehler: {result_data.get('error')}")
                    return False
                    
            except json.JSONDecodeError:
                logger.error("Fehler beim Dekodieren des JSON-Strings aus dem MCP-Format")
                return False
        else:
            logger.error("Unerwartetes Antwortformat")
            return False
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return False

def main():
    """Hauptfunktion"""
    logger.info("Starte Tests für die Datenbankschema-API...")
    
    # Alle Tests ausführen
    tests = [
        test_analyze_database,
        test_get_tables_with_details,
        test_get_table_details,
        test_mcp_analyze_database
    ]
    
    results = []
    for test in tests:
        try:
            success = test()
            results.append(success)
        except Exception as e:
            logger.error(f"Fehler beim Ausführen von {test.__name__}: {str(e)}")
            results.append(False)
    
    # Zusammenfassung erstellen
    total_tests = len(tests)
    passed_tests = results.count(True)
    failed_tests = results.count(False)
    
    logger.info("\n=== Testergebnisse ===")
    logger.info(f"Gesamt: {total_tests}")
    logger.info(f"Erfolgreich: {passed_tests}")
    logger.info(f"Fehlgeschlagen: {failed_tests}")
    
    # Exitcode basierend auf Testergebnissen
    if failed_tests > 0:
        logger.error("Einige Tests sind fehlgeschlagen!")
        sys.exit(1)
    else:
        logger.info("Alle Tests erfolgreich!")
        sys.exit(0)

if __name__ == "__main__":
    main()

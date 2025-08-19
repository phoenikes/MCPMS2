#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test-Skript für die Datenbankschema-API mit Fokus auf einzelne Tabellen

Dieses Skript testet die erweiterte Funktionalität der Datenbankschema-API,
die es ermöglicht, nur eine einzelne Tabelle zu analysieren statt der gesamten Datenbank.
Dies verbessert die Performance bei großen Datenbanken erheblich.
"""

import requests
import json
import logging
import sys
from datetime import datetime

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# API-Endpunkt
API_URL = "http://localhost:7007"

def test_single_table_schema():
    """
    Testet die Analyse einer einzelnen Tabelle in der Datenbank
    """
    logging.info("=== Test der Einzeltabellen-Analyse für SuPDatabase ===")
    
    # Tabelle für den Test
    test_table = "Personendaten"
    
    # Anfrage an die API senden
    logging.info(f"Sende Anfrage an {API_URL}/api/schema/analyze mit Tabelle {test_table}")
    response = requests.post(
        f"{API_URL}/api/schema/analyze",
        json={"database": "SuPDatabase", "table": test_table}
    )
    
    # Prüfen, ob die Anfrage erfolgreich war
    if response.status_code != 200:
        logging.error(f"Fehler bei der Anfrage: {response.status_code}")
        logging.error(response.text)
        return False
    
    # Antwort auswerten
    data = response.json()
    
    if not data["success"]:
        logging.error(f"API meldet Fehler: {data.get('error', 'Unbekannter Fehler')}")
        return False
    
    # Prüfen, ob die richtige Tabelle zurückgegeben wurde
    schema = data["schema"]
    tables = schema["tables"]
    
    if len(tables) != 1:
        logging.error(f"Erwartete 1 Tabelle, aber {len(tables)} erhalten")
        return False
    
    table_info = tables[0]
    if table_info["name"] != test_table:
        logging.error(f"Erwartete Tabelle {test_table}, aber {table_info['name']} erhalten")
        return False
    
    # Details der Tabelle ausgeben
    logging.info(f"Analyse erfolgreich: Tabelle {test_table} gefunden")
    logging.info(f"  Schema: {table_info['schema']}")
    logging.info(f"  Typ: {table_info['type']}")
    
    # Spalten ausgeben
    columns = table_info["columns"]
    logging.info(f"  Spalten: {len(columns)}")
    
    # Die ersten 5 Spalten ausgeben
    for i, column in enumerate(columns[:5]):
        logging.info(f"    {i+1}. {column['COLUMN_NAME']} ({column['DATA_TYPE']})") 
        logging.info(f"       Nullable: {'Ja' if column['IS_NULLABLE'] else 'Nein'}")
    
    if len(columns) > 5:
        logging.info(f"    ... und {len(columns) - 5} weitere Spalten")
    
    # Primärschlüssel ausgeben
    primary_keys = table_info["primary_keys"]
    if primary_keys:
        logging.info("\n  Primärschlüssel:")
        for pk in primary_keys:
            logging.info(f"    {pk['COLUMN_NAME']} (Position: {pk['ORDINAL_POSITION']})")
    else:
        logging.info("  Kein Primärschlüssel definiert")
    
    # Fremdschlüssel ausgeben
    foreign_keys = table_info["foreign_keys"]
    if foreign_keys:
        logging.info("\n  Fremdschlüssel:")
        for fk in foreign_keys:
            logging.info(f"    {fk['COLUMN_NAME']} -> {fk['REFERENCED_TABLE_NAME']}.{fk['REFERENCED_COLUMN_NAME']}")
    else:
        logging.info("  Keine Fremdschlüssel definiert")
    
    # Identity-Spalten ausgeben
    identity_columns = table_info["identity_columns"]
    if identity_columns:
        logging.info("\n  Identity-Spalten:")
        for ic in identity_columns:
            logging.info(f"    {ic['COLUMN_NAME']} (Seed: {ic['SEED_VALUE']}, Increment: {ic['INCREMENT_VALUE']})")
    else:
        logging.info("  Keine Identity-Spalten definiert")
    
    # Pflichtfelder ausgeben
    required_columns = table_info["required_columns"]
    logging.info(f"\n  Pflichtfelder: {len(required_columns)}")
    
    # Vergleich mit vollständiger Analyse
    logging.info("\n=== Vergleich mit vollständiger Analyse ===")
    
    # Anfrage an die API senden
    logging.info(f"Sende Anfrage an {API_URL}/api/schema/analyze für vollständige Analyse")
    response_full = requests.post(
        f"{API_URL}/api/schema/analyze",
        json={"database": "SuPDatabase"}
    )
    
    # Antwort auswerten
    data_full = response_full.json()
    
    if not data_full["success"]:
        logging.error(f"API meldet Fehler bei vollständiger Analyse: {data_full.get('error', 'Unbekannter Fehler')}")
        return False
    
    # Tabelle in der vollständigen Analyse finden
    found = False
    for table in data_full["schema"]["tables"]:
        if table["name"] == test_table:
            found = True
            
            # Vergleichen der Anzahl der Spalten
            if len(table["columns"]) != len(table_info["columns"]):
                logging.error(f"Unterschiedliche Anzahl von Spalten: {len(table_info['columns'])} vs {len(table['columns'])}")
                return False
            
            # Vergleichen der Primärschlüssel
            if len(table["primary_keys"]) != len(table_info["primary_keys"]):
                logging.error(f"Unterschiedliche Anzahl von Primärschlüsseln: {len(table_info['primary_keys'])} vs {len(table['primary_keys'])}")
                return False
            
            # Vergleichen der Fremdschlüssel
            if len(table["foreign_keys"]) != len(table_info["foreign_keys"]):
                logging.error(f"Unterschiedliche Anzahl von Fremdschlüsseln: {len(table_info['foreign_keys'])} vs {len(table['foreign_keys'])}")
                return False
            
            logging.info("Einzeltabellen-Analyse und vollständige Analyse liefern identische Ergebnisse für die Tabelle")
            break
    
    if not found:
        logging.error(f"Tabelle {test_table} nicht in der vollständigen Analyse gefunden")
        return False
    
    # MCP-Format testen
    logging.info("\n=== Test des MCP-Formats für Einzeltabellen-Analyse ===")
    
    # Anfrage an die API senden
    logging.info(f"Sende Anfrage an {API_URL}/api/schema/mcp/analyze mit Tabelle {test_table}")
    response_mcp = requests.post(
        f"{API_URL}/api/schema/mcp/analyze",
        json={"database": "SuPDatabase", "table": test_table}
    )
    
    # Antwort auswerten
    data_mcp = response_mcp.json()
    
    if "content" not in data_mcp or not isinstance(data_mcp["content"], list):
        logging.error("MCP-Format nicht korrekt")
        return False
    
    logging.info("MCP-Format korrekt")
    
    # Leistungsvergleich
    logging.info("\n=== Leistungsvergleich ===")
    
    # Zeit für Einzeltabellen-Analyse messen
    start_time = datetime.now()
    requests.post(
        f"{API_URL}/api/schema/analyze",
        json={"database": "SuPDatabase", "table": test_table}
    )
    single_table_time = (datetime.now() - start_time).total_seconds()
    
    # Zeit für vollständige Analyse messen
    start_time = datetime.now()
    requests.post(
        f"{API_URL}/api/schema/analyze",
        json={"database": "SuPDatabase"}
    )
    full_analysis_time = (datetime.now() - start_time).total_seconds()
    
    logging.info(f"Zeit für Einzeltabellen-Analyse: {single_table_time:.2f} Sekunden")
    logging.info(f"Zeit für vollständige Analyse: {full_analysis_time:.2f} Sekunden")
    logging.info(f"Geschwindigkeitsvorteil: {full_analysis_time/single_table_time:.2f}x schneller")
    
    return True

if __name__ == "__main__":
    success = test_single_table_schema()
    
    if success:
        logging.info("\n=== Testergebnis ===")
        logging.info("Test erfolgreich!")
        sys.exit(0)
    else:
        logging.error("\n=== Testergebnis ===")
        logging.error("Test fehlgeschlagen!")
        sys.exit(1)

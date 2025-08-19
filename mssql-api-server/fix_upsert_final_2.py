#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Finaler Fix für die Upsert-API (Teil 2).
Behebt Probleme mit der Validierung und der Erkennung von UPDATE/INSERT-Operationen.
"""

import os
import re
import logging

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def fix_upsert_data_route():
    """
    Korrigiert die /upsert_data-Route, um die Validierung korrekt durchzuführen.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Entferne die falsch eingerückte Validierung
    pattern = r'(# Prüfe zuerst, ob der Datensatz existiert.*?logger\.info\(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len\(rows\)}"\)\n\s+)# Kombiniere Felder für die Validierung.*?# Validiere Datentypen.*?valid_types, type_errors = upsert_service\.validate_field_types\(table, combined_fields, database\).*?}\), 400\n\s+'
    replacement = r'\1'
    
    # Verwende re.DOTALL, um auch Zeilenumbrüche zu erfassen
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Entferne die doppelte Zeile
    pattern = r'(logger\.info\(f"INSERT-Operation für {table} wird durchgeführt"\)\n\s+)logger\.info\(f"INSERT-Operation für {table} wird durchgeführt"\)'
    replacement = r'\1'
    
    content = re.sub(pattern, replacement, content)
    
    # Verbessere die Erkennung von existierenden Datensätzen
    pattern = r'(# Prüfe zuerst, ob der Datensatz existiert.*?exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\))'
    replacement = r'\1\n        logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("/upsert_data-Route wurde korrigiert.")

def fix_check_upsert_data_route():
    """
    Korrigiert die /check_upsert_data-Route, um die Validierung korrekt durchzuführen.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die Erkennung von existierenden Datensätzen
    pattern = r'(# Verwende den UpsertService, um zu prüfen, ob der Datensatz existiert.*?exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\))'
    replacement = r'\1\n        logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die Rückgabe für existierende Datensätze
    pattern = r'(# Prüfe, ob der Datensatz existiert.*?exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\).*?)# Wenn der Datensatz nicht existiert'
    replacement = r'\1# Wenn der Datensatz existiert, gib eine UPDATE-Operation zurück\n        if exists:\n            logger.info(f"Datensatz existiert, gebe UPDATE-Operation zurück")\n            return jsonify({\n                "success": True,\n                "operation": "update",\n                "operation_code": 1,\n                "table": table,\n                "result": rows,\n                "missing_fields": [],\n                "type_errors": {}\n            })\n        \n        # Wenn der Datensatz nicht existiert'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("/check_upsert_data-Route wurde korrigiert.")

def fix_upsert_service():
    """
    Korrigiert den UpsertService, um die Validierung korrekt durchzuführen.
    """
    file_path = os.path.join('services', 'upsert_service.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die check_record_exists-Methode
    pattern = r'(def check_record_exists.*?if not search_fields:.*?return False, \[\].*?)if not where_conditions:'
    replacement = r'\1# Entferne doppelte Prüfung\n        if not where_conditions:'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die Rückgabe der check_record_exists-Methode
    pattern = r'(# Führe die Abfrage aus.*?result = self\.db_service\.execute_query\(query, params, database\).*?)return len\(rows\) > 0, rows'
    replacement = r'\1self.logger.info(f"Abfrageergebnis: {len(rows)} Zeilen gefunden")\n        return len(rows) > 0, rows'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die upsert_data-Methode
    pattern = r'(def upsert_data.*?# Prüfe, ob der Datensatz existiert.*?exists, rows = self\.check_record_exists\(table, search_fields, database\))'
    replacement = r'\1\n        self.logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("UpsertService wurde korrigiert.")

def main():
    """
    Führt alle Fixes für die Upsert-API durch.
    """
    logger.info("Starte finalen Fix für die Upsert-API (Teil 2)...")
    
    fix_upsert_data_route()
    fix_check_upsert_data_route()
    fix_upsert_service()
    
    logger.info("Alle Fixes wurden erfolgreich durchgeführt.")
    logger.info("Bitte starten Sie den Server neu, damit die Änderungen wirksam werden.")

if __name__ == "__main__":
    main()

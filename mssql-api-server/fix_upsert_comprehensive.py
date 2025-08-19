#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Umfassender Fix für die Upsert-API.
Behebt Probleme mit leeren search_fields, der Erkennung existierender Datensätze
und der Validierung in den API-Routen.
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

def fix_upsert_service():
    """
    Verbessert die check_record_exists-Methode im UpsertService,
    um leere search_fields korrekt zu behandeln.
    """
    file_path = os.path.join('services', 'upsert_service.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Stelle sicher, dass die Methode leere search_fields korrekt behandelt
    pattern = r'(def check_record_exists.*?if not search_fields:.*?return False, \[\].*?)where_clause = " AND ".join\(where_conditions\)'
    replacement = r'\1if not where_conditions:\n            self.logger.warning(f"Keine gültigen Suchbedingungen für {table} gefunden, gehe von INSERT aus")\n            return False, []\n        \n        where_clause = " AND ".join(where_conditions)'
    
    # Verwende re.DOTALL, um auch Zeilenumbrüche zu erfassen
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("UpsertService wurde verbessert.")

def fix_check_upsert_data_route():
    """
    Verbessert die /check_upsert_data-Route, um leere search_fields korrekt zu behandeln
    und Validierungsfehler konsistent zurückzugeben.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die Behandlung von leeren search_fields
    pattern = r'(# Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist\n\s+if not search_fields:.*?exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\))'
    replacement = r'\1\n        logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows)}")'
    
    content = re.sub(pattern, replacement, content)
    
    # Stelle sicher, dass die Validierung korrekt durchgeführt wird
    pattern = r'(# Wenn der Datensatz nicht existiert, prüfe, ob alle Pflichtfelder für einen Insert vorhanden sind\n\s+if not exists:.*?)# Validiere Pflichtfelder'
    replacement = r'\1# Validiere Pflichtfelder\n            logger.info(f"Validiere Pflichtfelder für INSERT in {table}")'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("/check_upsert_data-Route wurde verbessert.")

def fix_upsert_data_route():
    """
    Verbessert die /upsert_data-Route, um doppelte Prüfungen zu entfernen
    und die Aktualisierung von Datensätzen zu verbessern.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Entferne doppelte Prüfungen
    pattern = r'(# Prüfe zuerst, ob der Datensatz existiert\n\s+# Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist.*?)# Kombiniere Felder für die Validierung'
    replacement = r'# Prüfe zuerst, ob der Datensatz existiert\n        # Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist\n        if not search_fields:\n            exists = False\n            rows = []\n            logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")\n        else:\n            exists, rows = upsert_service.check_record_exists(table, search_fields, database)\n            logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows)}")\n        \n        # Kombiniere Felder für die Validierung'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die Validierung für Updates
    pattern = r'(# Wenn es sich um einen Insert handelt, validiere Pflichtfelder und Datentypen\n\s+if not exists:)'
    replacement = r'# Wenn es sich um einen Insert handelt, validiere Pflichtfelder und Datentypen\n        if not exists:\n            logger.info(f"INSERT-Operation für {table} wird durchgeführt")'
    
    content = re.sub(pattern, replacement, content)
    
    # Stelle sicher, dass die Antwort konsistent ist
    pattern = r'(# Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind.*?)if not result\.get\(\'success\'\):'
    replacement = r'\1# Stelle sicher, dass success immer in der Antwort enthalten ist\n        if "success" not in result:\n            result["success"] = True\n            \n        if not result.get("success"):'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("/upsert_data-Route wurde verbessert.")

def fix_apis_upsert_functions():
    """
    Verbessert die Client-Funktionen check_upsert_data und upsert_data in APIs.py,
    um mit leeren search_fields umzugehen und Validierungsfehler korrekt zu behandeln.
    """
    file_path = 'APIs.py'
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die check_upsert_data-Funktion
    pattern = r'(# Prüfe auf Validierungsfehler in der Antwort.*?)# Für andere Fehler'
    replacement = r'\1# Stelle sicher, dass success korrekt gesetzt ist\n        if "success" not in result:\n            result["success"] = True\n            \n        # Für andere Fehler'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die upsert_data-Funktion
    pattern = r'(# Zuerst prüfen wir, ob der Datensatz existiert und validieren die Daten.*?)# Wenn die Prüfung fehlschlägt, geben wir den Fehler zurück'
    replacement = r'\1# Prüfe, ob search_fields leer ist und setze eine Warnung\n    if not search_fields:\n        logger.warning("Leere search_fields bei upsert_data - wird als INSERT behandelt")\n        \n    # Wenn die Prüfung fehlschlägt, geben wir den Fehler zurück'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("Client-Funktionen in APIs.py wurden verbessert.")

def main():
    """
    Führt alle Fixes für die Upsert-API durch.
    """
    logger.info("Starte umfassenden Fix für die Upsert-API...")
    
    fix_upsert_service()
    fix_check_upsert_data_route()
    fix_upsert_data_route()
    fix_apis_upsert_functions()
    
    logger.info("Alle Fixes wurden erfolgreich durchgeführt.")
    logger.info("Bitte starten Sie den Server neu, damit die Änderungen wirksam werden.")

if __name__ == "__main__":
    main()

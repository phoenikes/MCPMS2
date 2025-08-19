#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Direktes Skript zur Korrektur der API-Routen für check_upsert_data und upsert_data
in routes/api_tools.py, um leere search_fields korrekt zu behandeln.
"""

import os
import re

def fix_api_routes():
    """
    Korrigiert die API-Routen für check_upsert_data und upsert_data,
    um leere search_fields korrekt zu behandeln.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    # Lese die Datei ein
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Korrigiere die check_upsert_data-Route
    pattern_check = r'(\s+# Verwende den UpsertService, um zu prüfen, ob der Datensatz existiert\n\s+)exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\)'
    replacement_check = r'\1# Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist\n        if not search_fields:\n            exists = False\n            rows = []\n            logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")\n        else:\n            exists, rows = upsert_service.check_record_exists(table, search_fields, database)'
    
    content = re.sub(pattern_check, replacement_check, content)
    
    # Korrigiere die upsert_data-Route
    pattern_upsert = r'(\s+# Prüfe zuerst, ob der Datensatz existiert\n\s+)exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\)'
    replacement_upsert = r'\1# Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist\n        if not search_fields:\n            exists = False\n            rows = []\n            logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")\n        else:\n            exists, rows = upsert_service.check_record_exists(table, search_fields, database)'
    
    content = re.sub(pattern_upsert, replacement_upsert, content)
    
    # Schreibe die korrigierte Datei zurück
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    print("API-Routen wurden erfolgreich korrigiert!")

if __name__ == "__main__":
    fix_api_routes()

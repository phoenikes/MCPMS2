"""
Skript zum Korrigieren der MSSQL Upsert API Validierung

Dieses Skript korrigiert die Funktionen check_upsert_data und upsert_data in der APIs.py-Datei,
um sicherzustellen, dass die Validierung von Pflichtfeldern und Datentypen korrekt funktioniert.
"""

import re
import os

# Pfad zur APIs.py-Datei
apis_file_path = os.path.join(os.path.dirname(__file__), 'APIs.py')

# Lese den Inhalt der APIs.py-Datei
with open(apis_file_path, 'r', encoding='utf-8') as file:
    content = file.read()

# Korrigiere die check_upsert_data-Funktion
check_upsert_data_pattern = r"""    try:
        response = requests\.post\(url, json=payload, headers=headers\)
        response\.raise_for_status\(\)
        
        # Hole das JSON-Ergebnis
        result = response\.json\(\)
        
        # Prüfe, ob die Antwort einen Fehler enthält
        if not result\.get\('success', True\):
            logger\.warning\(f"API-Fehler: {result\.get\('error', 'Unbekannter Fehler'\)}"\)
            # Gib den Fehler zurück, damit die Tests ihn erkennen können
            return result
        
        return result"""

check_upsert_data_replacement = """    try:
        response = requests.post(url, json=payload, headers=headers)
        
        # Hole das JSON-Ergebnis, auch wenn der Statuscode ein Fehler ist
        result = response.json()
        
        # Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind
        if 'missing_fields' not in result:
            result['missing_fields'] = []
            
        if 'type_errors' not in result:
            result['type_errors'] = {}
        
        # Wenn der Statuscode 400 ist, bedeutet das, dass die Validierung fehlgeschlagen ist
        if response.status_code == 400:
            logger.warning(f"Validierungsfehler: {result.get('error', 'Unbekannter Fehler')}")
            # Stelle sicher, dass success auf False gesetzt ist
            result['success'] = False
            return result
            
        # Für andere Fehler
        response.raise_for_status()
        
        # Prüfe, ob die Antwort einen Fehler enthält
        if not result.get('success', True):
            logger.warning(f"API-Fehler: {result.get('error', 'Unbekannter Fehler')}")
            # Gib den Fehler zurück, damit die Tests ihn erkennen können
            return result
        
        return result"""

# Korrigiere die upsert_data-Funktion
upsert_data_pattern = r"""        # Prüfe auf fehlende Pflichtfelder
        if check_result\.get\('missing_fields'\) and len\(check_result\.get\('missing_fields', \[\]\)\) > 0:
            error_msg = f"Fehlende Pflichtfelder: {', '\.join\(check_result\['missing_fields'\]\)}"
            logger\.warning\(error_msg\)
            return {"success": False, "error": error_msg, "missing_fields": check_result\['missing_fields'\]}
        
        # Prüfe auf Typfehler
        if check_result\.get\('type_errors'\) and len\(check_result\.get\('type_errors', {}\)\) > 0:
            error_msg = f"Ungültige Datentypen: {check_result\['type_errors'\]}"
            logger\.warning\(error_msg\)
            return {"success": False, "error": error_msg, "type_errors": check_result\['type_errors'\]}"""

upsert_data_replacement = """        # Prüfe auf fehlende Pflichtfelder
        if check_result.get('missing_fields') and len(check_result.get('missing_fields', [])) > 0:
            error_msg = f"Fehlende Pflichtfelder: {', '.join(check_result['missing_fields'])}"
            logger.warning(error_msg)
            return {"success": False, "error": error_msg, "missing_fields": check_result['missing_fields'], "operation": "insert", "operation_code": 2, "table": table}
        
        # Prüfe auf Typfehler
        if check_result.get('type_errors') and len(check_result.get('type_errors', {})) > 0:
            error_msg = f"Ungültige Datentypen: {check_result['type_errors']}"
            logger.warning(error_msg)
            return {"success": False, "error": error_msg, "type_errors": check_result['type_errors'], "operation": "insert", "operation_code": 2, "table": table}"""

# Wende die Ersetzungen an
content = re.sub(check_upsert_data_pattern, check_upsert_data_replacement, content)
content = re.sub(upsert_data_pattern, upsert_data_replacement, content)

# Schreibe den korrigierten Inhalt zurück in die Datei
with open(apis_file_path, 'w', encoding='utf-8') as file:
    file.write(content)

print("Die MSSQL Upsert API wurde erfolgreich korrigiert.")
print("Führen Sie 'python -m Test.test_improved_upsert' aus, um die Korrekturen zu testen.")

"""
Direktes Skript zum Korrigieren der MSSQL Upsert API Validierung

Dieses Skript korrigiert die Funktionen check_upsert_data und upsert_data in der APIs.py-Datei,
indem es die Dateien direkt bearbeitet, ohne reguläre Ausdrücke zu verwenden.
"""

import os

# Pfad zur APIs.py-Datei
apis_file_path = os.path.join(os.path.dirname(__file__), 'APIs.py')

# Lese den Inhalt der APIs.py-Datei
with open(apis_file_path, 'r', encoding='utf-8') as file:
    lines = file.readlines()

# Korrigiere die check_upsert_data-Funktion
check_upsert_start = 0
check_upsert_end = 0
for i, line in enumerate(lines):
    if 'def check_upsert_data(' in line:
        check_upsert_start = i
    if check_upsert_start > 0 and 'def ' in line and 'check_upsert_data' not in line:
        check_upsert_end = i
        break

if check_upsert_start > 0 and check_upsert_end > check_upsert_start:
    # Finde die Zeile mit response = requests.post
    for i in range(check_upsert_start, check_upsert_end):
        if 'response = requests.post' in lines[i]:
            # Ersetze die nächsten Zeilen mit dem korrigierten Code
            j = i + 1
            while j < check_upsert_end and 'try:' not in lines[j] and 'except' not in lines[j]:
                if 'response.raise_for_status()' in lines[j]:
                    # Ersetze diese Zeile und füge den neuen Code ein
                    new_code = [
                        '\n',
                        '        # Hole das JSON-Ergebnis, auch wenn der Statuscode ein Fehler ist\n',
                        '        result = response.json()\n',
                        '\n',
                        '        # Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind\n',
                        '        if \'missing_fields\' not in result:\n',
                        '            result[\'missing_fields\'] = []\n',
                        '\n',
                        '        if \'type_errors\' not in result:\n',
                        '            result[\'type_errors\'] = {}\n',
                        '\n',
                        '        # Wenn der Statuscode 400 ist, bedeutet das, dass die Validierung fehlgeschlagen ist\n',
                        '        if response.status_code == 400:\n',
                        '            logger.warning(f"Validierungsfehler: {result.get(\'error\', \'Unbekannter Fehler\')})")\n',
                        '            # Stelle sicher, dass success auf False gesetzt ist\n',
                        '            result[\'success\'] = False\n',
                        '            return result\n',
                        '\n',
                        '        # Für andere Fehler\n',
                        '        response.raise_for_status()\n'
                    ]
                    lines[j:j+1] = new_code
                    break
                j += 1
            break

# Korrigiere die upsert_data-Funktion
upsert_data_start = 0
upsert_data_end = 0
for i, line in enumerate(lines):
    if 'def upsert_data(' in line:
        upsert_data_start = i
    if upsert_data_start > 0 and 'def ' in line and 'upsert_data(' not in line:
        upsert_data_end = i
        break

if upsert_data_end == 0:  # Falls es die letzte Funktion in der Datei ist
    upsert_data_end = len(lines)

if upsert_data_start > 0 and upsert_data_end > upsert_data_start:
    # Finde die Zeilen mit den Validierungsprüfungen
    for i in range(upsert_data_start, upsert_data_end):
        if 'if check_result.get(\'missing_fields\')' in lines[i]:
            # Finde das Ende dieser Bedingung
            j = i + 1
            while j < upsert_data_end and '}' not in lines[j]:
                j += 1
            if j < upsert_data_end:
                # Ersetze die Zeile mit der Rückgabe
                for k in range(i, j+1):
                    if 'return {' in lines[k]:
                        lines[k] = '            return {"success": False, "error": error_msg, "missing_fields": check_result[\'missing_fields\'], "operation": "insert", "operation_code": 2, "table": table}\n'
                        break
        
        if 'if check_result.get(\'type_errors\')' in lines[i]:
            # Finde das Ende dieser Bedingung
            j = i + 1
            while j < upsert_data_end and '}' not in lines[j]:
                j += 1
            if j < upsert_data_end:
                # Ersetze die Zeile mit der Rückgabe
                for k in range(i, j+1):
                    if 'return {' in lines[k]:
                        lines[k] = '            return {"success": False, "error": error_msg, "type_errors": check_result[\'type_errors\'], "operation": "insert", "operation_code": 2, "table": table}\n'
                        break

# Schreibe den korrigierten Inhalt zurück in die Datei
with open(apis_file_path, 'w', encoding='utf-8') as file:
    file.writelines(lines)

print("Die MSSQL Upsert API wurde direkt korrigiert.")
print("Führen Sie 'python -m Test.test_improved_upsert' aus, um die Korrekturen zu testen.")

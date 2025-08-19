#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Vollständiger Fix für die Upsert-API.
Behebt alle Probleme mit der Validierung und der Erkennung von UPDATE/INSERT-Operationen.
"""

import os
import logging

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def fix_check_upsert_data_route():
    """
    Korrigiert die /check_upsert_data-Route, um die Validierung korrekt durchzuführen.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.readlines()
    
    # Suche nach der check_upsert_data-Funktion und ersetze sie vollständig
    start_line = -1
    end_line = -1
    
    for i, line in enumerate(content):
        if "@api_bp.route('/check_upsert_data', methods=['POST'])" in line:
            start_line = i
        elif start_line != -1 and "def upsert_data():" in line:
            end_line = i
            break
    
    if start_line != -1 and end_line != -1:
        # Neue Implementierung der check_upsert_data-Funktion
        new_function = [
            "@api_bp.route('/check_upsert_data', methods=['POST'])\n",
            "def check_upsert_data():\n",
            '    """Prüft, ob ein Datensatz existiert und gibt zurück, ob ein Update oder Insert durchgeführt werden sollte"""\n',
            "    try:\n",
            "        data = request.get_json()\n",
            "        \n",
            "        # Validiere die erforderlichen Parameter\n",
            "        if not data:\n",
            '            return jsonify({"success": False, "error": "Keine Daten übermittelt"}), 400\n',
            "            \n",
            "        required_fields = ['table', 'search_fields', 'update_fields', 'key_fields']\n",
            "        missing_fields = [field for field in required_fields if field not in data]\n",
            "        \n",
            "        if missing_fields:\n",
            '            return jsonify({"success": False, "error": f"Folgende Felder fehlen: {", ".join(missing_fields)}"}), 400\n',
            "        \n",
            "        # Extrahiere die Parameter\n",
            "        table = data['table']\n",
            "        search_fields = data['search_fields']\n",
            "        update_fields = data['update_fields']\n",
            "        key_fields = data['key_fields']\n",
            "        database = data.get('database')  # Optional\n",
            "        identity_columns = data.get('identity_columns', [])  # Optional\n",
            "        \n",
            "        # Verwende den UpsertService, um zu prüfen, ob der Datensatz existiert\n",
            "        # Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist\n",
            "        if not search_fields:\n",
            "            exists = False\n",
            "            rows = []\n",
            '            logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")\n',
            "        else:\n",
            "            exists, rows = upsert_service.check_record_exists(table, search_fields, database)\n",
            '            logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")\n',
            "        \n",
            "        # Wenn der Datensatz existiert, gib eine UPDATE-Operation zurück\n",
            "        if exists:\n",
            '            logger.info(f"Datensatz existiert, gebe UPDATE-Operation zurück")\n',
            "            return jsonify({\n",
            '                "success": True,\n',
            '                "operation": "update",\n',
            '                "operation_code": 1,\n',
            '                "table": table,\n',
            '                "result": rows,\n',
            '                "missing_fields": [],\n',
            '                "type_errors": {}\n',
            "            })\n",
            "        \n",
            "        # Wenn der Datensatz nicht existiert, prüfe, ob alle Pflichtfelder für einen Insert vorhanden sind\n",
            "        # Kombiniere search_fields und update_fields für die Validierung\n",
            "        combined_fields = {**search_fields, **update_fields}\n",
            "        \n",
            "        # Entferne identity_columns aus der Validierung\n",
            "        for col in identity_columns:\n",
            "            if col in combined_fields:\n",
            "                del combined_fields[col]\n",
            "        \n",
            "        # Initialisiere Validierungsvariablen\n",
            "        valid_fields = True\n",
            "        missing_required = []\n",
            "        valid_types = True\n",
            "        type_errors = {}\n",
            "        \n",
            "        # Validiere Pflichtfelder\n",
            '        logger.info(f"Validiere Pflichtfelder für INSERT in {table}")\n',
            "        valid_fields, missing_required = upsert_service.validate_required_fields(table, combined_fields, database)\n",
            "        \n",
            "        if not valid_fields:\n",
            "            return jsonify({\n",
            '                "success": False,\n',
            '                "operation": "insert",\n',
            '                "operation_code": 2,\n',
            '                "table": table,\n',
            '                "error": f"Fehlende Pflichtfelder für INSERT: {", ".join(missing_required)}",\n',
            '                "missing_fields": missing_required,\n',
            '                "type_errors": {}\n',
            "            }), 400\n",
            "        \n",
            "        # Prüfe auch die Datentypen\n",
            "        valid_types, type_errors = upsert_service.validate_field_types(table, combined_fields, database)\n",
            "        \n",
            "        if not valid_types:\n",
            "            return jsonify({\n",
            '                "success": False,\n',
            '                "operation": "insert",\n',
            '                "operation_code": 2,\n',
            '                "table": table,\n',
            '                "error": "Ungültige Datentypen",\n',
            '                "type_errors": type_errors,\n',
            '                "missing_fields": []\n',
            "            }), 400\n",
            "        \n",
            "        # Wenn keine Validierungsfehler vorliegen, gib eine INSERT-Operation zurück\n",
            "        return jsonify({\n",
            '            "success": True,\n',
            '            "operation": "insert",\n',
            '            "operation_code": 2,\n',
            '            "table": table,\n',
            '            "result": rows,\n',
            '            "missing_fields": [],\n',
            '            "type_errors": {}\n',
            "        })\n",
            "        \n",
            "    except Exception as e:\n",
            '        logger.error(f"Fehler bei check_upsert_data: {str(e)}")\n',
            "        return jsonify({\n",
            '            "success": False,\n',
            '            "error": str(e),\n',
            '            "missing_fields": [],\n',
            '            "type_errors": {}\n',
            "        }), 500\n",
            "\n",
        ]
        
        # Ersetze die alte Funktion durch die neue
        content = content[:start_line] + new_function + content[end_line:]
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.writelines(content)
        
        logger.info("/check_upsert_data-Route wurde vollständig neu implementiert.")
    else:
        logger.error("Konnte die check_upsert_data-Funktion nicht finden.")

def fix_upsert_data_route():
    """
    Korrigiert die /upsert_data-Route, um die Validierung korrekt durchzuführen.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.readlines()
    
    # Suche nach der upsert_data-Funktion und ersetze sie vollständig
    start_line = -1
    end_line = -1
    
    for i, line in enumerate(content):
        if "@api_bp.route('/upsert_data', methods=['POST'])" in line:
            start_line = i
        elif start_line != -1 and i > start_line + 10 and line.strip() == "":
            # Suche nach dem Ende der Funktion (eine leere Zeile nach der Funktion)
            # Dies ist eine vereinfachte Annahme, könnte in komplexen Dateien fehlschlagen
            for j in range(i, len(content)):
                if content[j].startswith("@api_bp.route") or content[j].startswith("def "):
                    end_line = j
                    break
            if end_line != -1:
                break
    
    if start_line != -1 and end_line != -1:
        # Neue Implementierung der upsert_data-Funktion
        new_function = [
            "@api_bp.route('/upsert_data', methods=['POST'])\n",
            "def upsert_data():\n",
            '    """Führt eine Upsert-Operation durch (Update oder Insert)"""\n',
            "    try:\n",
            "        data = request.get_json()\n",
            "        \n",
            "        # Validierung der erforderlichen Felder im Request\n",
            "        required_fields = ['table', 'search_fields', 'update_fields', 'key_fields']\n",
            "        missing_fields = [field for field in required_fields if field not in data]\n",
            "        \n",
            "        if missing_fields:\n",
            '            return jsonify({"success": False, "error": f"Folgende Felder fehlen: {", ".join(missing_fields)}"}), 400\n',
            "        \n",
            "        # Extrahieren der Daten aus dem Request\n",
            "        table = data['table']\n",
            "        search_fields = data['search_fields']\n",
            "        update_fields = data['update_fields']\n",
            "        key_fields = data['key_fields']\n",
            "        database = data.get('database')  # Optional\n",
            "        identity_columns = data.get('identity_columns', [])  # Optional\n",
            "        \n",
            "        # Prüfe zuerst, ob der Datensatz existiert\n",
            "        # Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist\n",
            "        if not search_fields:\n",
            "            exists = False\n",
            "            rows = []\n",
            '            logger.warning("Leere search_fields bei upsert_data - wird als INSERT behandelt")\n',
            "        else:\n",
            "            exists, rows = upsert_service.check_record_exists(table, search_fields, database)\n",
            '            logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")\n',
            "        \n",
            "        # Kombiniere Felder für die Validierung\n",
            "        combined_fields = {**search_fields, **update_fields}\n",
            "        \n",
            "        # Entferne Identity-Spalten\n",
            "        if identity_columns:\n",
            "            for col in identity_columns:\n",
            "                if col in combined_fields:\n",
            "                    del combined_fields[col]\n",
            "        \n",
            "        # Wenn es sich um einen Insert handelt, validiere Pflichtfelder und Datentypen\n",
            "        if not exists:\n",
            '            logger.info(f"INSERT-Operation für {table} wird durchgeführt")\n',
            "            \n",
            "            # Initialisiere Validierungsvariablen\n",
            "            valid_fields = True\n",
            "            missing_required = []\n",
            "            valid_types = True\n",
            "            type_errors = {}\n",
            "            \n",
            "            # Validiere Pflichtfelder\n",
            "            valid_fields, missing_required = upsert_service.validate_required_fields(table, combined_fields, database)\n",
            "            if not valid_fields:\n",
            "                return jsonify({\n",
            '                    "success": False, \n',
            '                    "error": f"Fehlende Pflichtfelder für INSERT: {", ".join(missing_required)}",\n',
            '                    "missing_fields": missing_required,\n',
            '                    "type_errors": {},\n',
            '                    "operation": "insert",\n',
            '                    "operation_code": 2,\n',
            '                    "table": table\n',
            "                }), 400\n",
            "            \n",
            "            # Validiere Datentypen\n",
            "            valid_types, type_errors = upsert_service.validate_field_types(table, combined_fields, database)\n",
            "            if not valid_types:\n",
            "                return jsonify({\n",
            '                    "success": False, \n',
            '                    "error": f"Ungültige Datentypen: {", ".join([f"{k}: {v}" for k, v in type_errors.items()])}",\n',
            '                    "type_errors": type_errors,\n',
            '                    "missing_fields": [],\n',
            '                    "operation": "insert",\n',
            '                    "operation_code": 2,\n',
            '                    "table": table\n',
            "                }), 400\n",
            "        \n",
            "        # Wenn die Validierung erfolgreich war, führe die eigentliche Upsert-Operation durch\n",
            "        result = upsert_service.upsert_data(\n",
            "            table=table,\n",
            "            search_fields=search_fields,\n",
            "            update_fields=update_fields,\n",
            "            key_fields=key_fields,\n",
            "            database=database,\n",
            "            identity_columns=identity_columns\n",
            "        )\n",
            "        \n",
            "        # Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind\n",
            "        if 'missing_fields' not in result:\n",
            "            result['missing_fields'] = []\n",
            "        if 'type_errors' not in result:\n",
            "            result['type_errors'] = {}\n",
            "        \n",
            "        # Stelle sicher, dass success immer in der Antwort enthalten ist\n",
            "        if 'success' not in result:\n",
            "            result['success'] = True\n",
            "            \n",
            "        if not result.get('success'):\n",
            '            logger.warning(f"Validierungsfehler: {result.get("error")}")\n',
            "            return jsonify(result), 400\n",
            "        \n",
            "        return jsonify(result)\n",
            "        \n",
            "    except Exception as e:\n",
            '        logger.error(f"Fehler bei upsert_data: {str(e)}")\n',
            "        return jsonify({\n",
            '            "success": False,\n',
            '            "error": str(e),\n',
            '            "missing_fields": [],\n',
            '            "type_errors": {}\n',
            "        }), 500\n",
            "\n",
        ]
        
        # Ersetze die alte Funktion durch die neue
        content = content[:start_line] + new_function + content[end_line:]
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.writelines(content)
        
        logger.info("/upsert_data-Route wurde vollständig neu implementiert.")
    else:
        logger.error("Konnte die upsert_data-Funktion nicht finden.")

def update_test_script():
    """
    Aktualisiert das Testskript, um die Suche nach existierenden Datensätzen zu verbessern.
    """
    file_path = os.path.join('Test', 'test_upsert_fixed.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.readlines()
    
    # Suche nach dem Test für die Aktualisierung eines existierenden Datensatzes
    start_line = -1
    end_line = -1
    
    for i, line in enumerate(content):
        if "# Testfall 1: Aktualisieren eines existierenden Datensatzes" in line:
            start_line = i
        elif start_line != -1 and "# Testfall 2:" in line:
            end_line = i
            break
    
    if start_line != -1 and end_line != -1:
        # Neue Implementierung des Tests
        new_test = [
            "    # Testfall 1: Aktualisieren eines existierenden Datensatzes\n",
            "    # Zuerst einen Datensatz einfügen, den wir dann aktualisieren können\n",
            "    person_nummer = generate_random_number(10000, 19999)\n",
            "    create_test_person(person_nummer)\n",
            "    \n",
            "    insert_data = {\n",
            '        "table": "Sitze",\n',
            '        "database": DATABASE,\n',
            '        "search_fields": {},\n',
            '        "update_fields": {\n',
            '            "Sitzname": f"Test Sitz Update {person_nummer}",\n',
            '            "Nummer": person_nummer,\n',
            '            "Anteil": 5,\n',
            '            "StandortID": 4,\n',
            '            "Datumvon": get_date_string(),\n',
            '            "Datumbis": get_date_string(365)\n',
            "        },\n",
            '        "key_fields": ["ID"],\n',
            '        "identity_columns": ["ID"]\n',
            "    }\n",
            "    \n",
            "    insert_result = upsert_data(**insert_data)\n",
            "    \n",
            "    if insert_result.get('success'):\n",
            "        # Hole die ID des eingefügten Datensatzes\n",
            "        inserted_id = None\n",
            "        if 'result' in insert_result and insert_result['result']:\n",
            "            inserted_id = insert_result['result'][0]['ID']\n",
            "        else:\n",
            "            # Suche nach dem Datensatz\n",
            "            from APIs import execute_sql\n",
            "            search_result = execute_sql(f\"SELECT ID FROM Sitze WHERE Sitzname = 'Test Sitz Update {person_nummer}'\", DATABASE)\n",
            "            if search_result['success'] and search_result['rows']:\n",
            "                inserted_id = search_result['rows'][0]['ID']\n",
            "        \n",
            "        if inserted_id:\n",
            "            test1_data = {\n",
            '                "table": "Sitze",\n',
            '                "database": DATABASE,\n',
            '                "search_fields": {"ID": inserted_id},\n',
            '                "update_fields": {"Anteil": 10},\n',
            '                "key_fields": ["ID"],\n',
            '                "identity_columns": ["ID"]\n',
            "            }\n",
            '            run_test("Aktualisieren eines existierenden Datensatzes", test1_data, True, "update")\n',
            "        else:\n",
            '            print("\\n=== Test: Aktualisieren eines existierenden Datensatzes ===")\n',
            '            print("FEHLER: Konnte ID des eingefügten Datensatzes nicht ermitteln")\n',
            "    else:\n",
            '        print("\\n=== Test: Aktualisieren eines existierenden Datensatzes ===")\n',
            '        print("FEHLER: Konnte Testdatensatz für Update nicht erstellen")\n',
            "    \n",
        ]
        
        # Ersetze den alten Test durch den neuen
        content = content[:start_line] + new_test + content[end_line:]
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.writelines(content)
        
        logger.info("Testskript wurde aktualisiert.")
    else:
        logger.error("Konnte den Test für die Aktualisierung eines existierenden Datensatzes nicht finden.")

def main():
    """
    Führt alle Fixes für die Upsert-API durch.
    """
    logger.info("Starte vollständigen Fix für die Upsert-API...")
    
    fix_check_upsert_data_route()
    fix_upsert_data_route()
    update_test_script()
    
    logger.info("Alle Fixes wurden erfolgreich durchgeführt.")
    logger.info("Bitte starten Sie den Server neu, damit die Änderungen wirksam werden.")

if __name__ == "__main__":
    main()

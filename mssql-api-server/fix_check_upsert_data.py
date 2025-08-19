#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Gezielter Fix für die check_upsert_data-Route.
Behebt das Problem mit der valid_fields-Variable.
"""

import os
import logging
import re

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def fix_check_upsert_data_route():
    """
    Korrigiert die check_upsert_data-Route in der API.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Suche nach der check_upsert_data-Funktion
    pattern = r'@api_bp\.route\(\'/check_upsert_data\', methods=\[\'POST\'\]\)\s*def check_upsert_data\(\):'
    match = re.search(pattern, content)
    
    if match:
        # Neue Implementierung der check_upsert_data-Funktion
        new_function = """@api_bp.route('/check_upsert_data', methods=['POST'])
def check_upsert_data():
    \"\"\"Prüft, ob ein Datensatz existiert und gibt zurück, ob ein Update oder Insert durchgeführt werden sollte\"\"\"
    try:
        data = request.get_json()
        
        # Validiere die erforderlichen Parameter
        if not data:
            return jsonify({"success": False, "error": "Keine Daten übermittelt"}), 400
            
        required_fields = ['table', 'search_fields', 'update_fields', 'key_fields']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({"success": False, "error": f"Folgende Felder fehlen: {', '.join(missing_fields)}"}), 400
        
        # Extrahiere die Parameter
        table = data['table']
        search_fields = data['search_fields']
        update_fields = data['update_fields']
        key_fields = data['key_fields']
        database = data.get('database')  # Optional
        identity_columns = data.get('identity_columns', [])  # Optional
        
        # Verwende den UpsertService, um zu prüfen, ob der Datensatz existiert
        # Bei leeren search_fields gehen wir direkt davon aus, dass es ein INSERT ist
        if not search_fields:
            exists = False
            rows = []
            logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")
        else:
            exists, rows = upsert_service.check_record_exists(table, search_fields, database)
            logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")
        
        # Wenn der Datensatz existiert, gib eine UPDATE-Operation zurück
        if exists:
            logger.info(f"Datensatz existiert, gebe UPDATE-Operation zurück")
            return jsonify({
                "success": True,
                "operation": "update",
                "operation_code": 1,
                "table": table,
                "result": rows,
                "missing_fields": [],
                "type_errors": {}
            })
        
        # Wenn der Datensatz nicht existiert, prüfe, ob alle Pflichtfelder für einen Insert vorhanden sind
        # Kombiniere search_fields und update_fields für die Validierung
        combined_fields = {**search_fields, **update_fields}
        
        # Entferne identity_columns aus der Validierung
        for col in identity_columns:
            if col in combined_fields:
                del combined_fields[col]
        
        # Initialisiere Validierungsvariablen
        valid_fields = True
        missing_required = []
        valid_types = True
        type_errors = {}
        
        # Validiere Pflichtfelder
        logger.info(f"Validiere Pflichtfelder für INSERT in {table}")
        valid_fields, missing_required = upsert_service.validate_required_fields(table, combined_fields, database)
        
        if not valid_fields:
            return jsonify({
                "success": False,
                "operation": "insert",
                "operation_code": 2,
                "table": table,
                "error": f"Fehlende Pflichtfelder für INSERT: {', '.join(missing_required)}",
                "missing_fields": missing_required,
                "type_errors": {}
            }), 400
        
        # Prüfe auch die Datentypen
        valid_types, type_errors = upsert_service.validate_field_types(table, combined_fields, database)
        
        if not valid_types:
            return jsonify({
                "success": False,
                "operation": "insert",
                "operation_code": 2,
                "table": table,
                "error": "Ungültige Datentypen",
                "type_errors": type_errors,
                "missing_fields": []
            }), 400
        
        # Wenn keine Validierungsfehler vorliegen, gib eine INSERT-Operation zurück
        return jsonify({
            "success": True,
            "operation": "insert",
            "operation_code": 2,
            "table": table,
            "result": rows,
            "missing_fields": [],
            "type_errors": {}
        })
        
    except Exception as e:
        logger.error(f"Fehler bei check_upsert_data: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "missing_fields": [],
            "type_errors": {}
        }), 500"""
        
        # Finde das Ende der Funktion
        end_pattern = r'@api_bp\.route\(\'/upsert_data\', methods=\[\'POST\'\]\)'
        end_match = re.search(end_pattern, content)
        
        if end_match:
            # Ersetze die alte Funktion durch die neue
            start_pos = match.start()
            end_pos = end_match.start()
            
            new_content = content[:start_pos] + new_function + "\n\n" + content[end_pos:]
            
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(new_content)
            
            logger.info("check_upsert_data-Route wurde erfolgreich korrigiert.")
            return True
        else:
            logger.error("Konnte das Ende der check_upsert_data-Funktion nicht finden.")
            return False
    else:
        logger.error("Konnte die check_upsert_data-Funktion nicht finden.")
        return False

def main():
    """
    Führt den Fix für die check_upsert_data-Route durch.
    """
    logger.info("Starte Fix für die check_upsert_data-Route...")
    
    success = fix_check_upsert_data_route()
    
    if success:
        logger.info("Fix wurde erfolgreich durchgeführt.")
        logger.info("Bitte starten Sie den Server neu, damit die Änderungen wirksam werden.")
    else:
        logger.error("Fix konnte nicht durchgeführt werden.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Finaler Fix für die Upsert-API.
Behebt das Problem mit der Validierung bei UPDATE-Operationen.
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
    Korrigiert die check_upsert_data-Route, um auch bei UPDATE-Operationen die Datentypen zu validieren.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Suche nach dem Teil der check_upsert_data-Funktion, der die UPDATE-Operation zurückgibt
    pattern = r'# Wenn der Datensatz existiert, gib eine UPDATE-Operation zurück\s*if exists:.*?return jsonify\(\{.*?"success": True,.*?"operation": "update",.*?\}\)'
    
    # Verwende re.DOTALL, um auch Zeilenumbrüche zu berücksichtigen
    match = re.search(pattern, content, re.DOTALL)
    
    if match:
        # Neue Implementierung des UPDATE-Teils mit Datentyp-Validierung
        new_update_code = """# Wenn der Datensatz existiert, gib eine UPDATE-Operation zurück
        if exists:
            logger.info(f"Datensatz existiert, validiere Datentypen für UPDATE")
            
            # Validiere nur die Datentypen für Update-Operationen
            valid_types, type_errors = upsert_service.validate_field_types(table, update_fields, database)
            if not valid_types:
                return jsonify({
                    "success": False,
                    "operation": "update",
                    "operation_code": 1,
                    "table": table,
                    "error": f"Ungültige Datentypen für UPDATE: {', '.join([f'{k}: {v}' for k, v in type_errors.items()])}",
                    "type_errors": type_errors,
                    "missing_fields": []
                }), 400
            
            logger.info(f"Datensatz existiert, gebe UPDATE-Operation zurück")
            return jsonify({
                "success": True,
                "operation": "update",
                "operation_code": 1,
                "table": table,
                "result": rows,
                "missing_fields": [],
                "type_errors": {}
            })"""
        
        # Ersetze den alten Code durch den neuen
        new_content = content.replace(match.group(0), new_update_code)
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(new_content)
        
        logger.info("check_upsert_data-Route wurde für UPDATE-Validierung korrigiert.")
        return True
    else:
        logger.error("Konnte den UPDATE-Teil in der check_upsert_data-Funktion nicht finden.")
        return False

def main():
    """
    Führt den Fix für die UPDATE-Validierung durch.
    """
    logger.info("Starte Fix für die UPDATE-Validierung...")
    
    success = fix_check_upsert_data_route()
    
    if success:
        logger.info("Fix wurde erfolgreich durchgeführt.")
        logger.info("Bitte starten Sie den Server neu, damit die Änderungen wirksam werden.")
    else:
        logger.error("Fix konnte nicht durchgeführt werden.")

if __name__ == "__main__":
    main()

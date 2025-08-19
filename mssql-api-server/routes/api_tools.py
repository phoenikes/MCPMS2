"""
API-Endpunkte für MCP-Tools
"""
import logging
from flask import Blueprint, request, jsonify, current_app
from services.database_service import db_service
from services.upsert_service import UpsertService

# Initialisiere Services
upsert_service = UpsertService()

logger = logging.getLogger(__name__)
api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/tools', methods=['GET'])
def get_tools():
    """Gibt eine Liste aller verfügbaren Tools zurück"""
    tools = [
        {
            "name": "execute_sql",
            "description": "Führt SQL-Abfragen aus",
            "parameters": {
                "query": {"type": "string", "required": True, "description": "SQL-Abfrage"},
                "database": {"type": "string", "required": False, "description": "Datenbankname für diese Abfrage"}
            }
        },
        {
            "name": "list_tables",
            "description": "Listet alle Tabellen auf",
            "parameters": {
                "database": {"type": "string", "required": False, "description": "Datenbankname"}
            }
        },
        {
            "name": "describe_table",
            "description": "Beschreibt eine Tabelle",
            "parameters": {
                "tableName": {"type": "string", "required": True, "description": "Tabellenname"},
                "database": {"type": "string", "required": False, "description": "Datenbankname"}
            }
        },
        {
            "name": "list_databases",
            "description": "Listet alle Datenbanken auf",
            "parameters": {}
        },
        {
            "name": "check_upsert_data",
            "description": "Prüft, ob ein Datensatz existiert und gibt zurück, ob ein Update oder Insert durchgeführt werden sollte",
            "parameters": {
                "table": {"type": "string", "required": True, "description": "Tabellenname"},
                "database": {"type": "string", "required": False, "description": "Datenbankname"},
                "search_fields": {"type": "object", "required": True, "description": "Suchfelder und -werte"},
                "update_fields": {"type": "object", "required": True, "description": "Zu aktualisierende Felder und Werte"},
                "key_fields": {"type": "array", "required": True, "description": "Schlüsselfelder für die Suche"},
                "identity_columns": {"type": "array", "required": False, "description": "Identity-Spalten (optional)"}
            }
        },
        {
            "name": "change_database",
            "description": "Wechselt die aktive Datenbank",
            "parameters": {
                "database": {"type": "string", "required": True, "description": "Name der Datenbank, zu der gewechselt werden soll"}
            }
        },
        {
            "name": "backup_database",
            "description": "Erstellt ein Backup einer Datenbank",
            "parameters": {
                "database": {"type": "string", "required": True, "description": "Name der zu sichernden Datenbank"},
                "backup_path": {"type": "string", "required": True, "description": "Pfad, an dem das Backup gespeichert werden soll (z.B. 'P:\\')"}, 
                "backup_filename": {"type": "string", "required": True, "description": "Name der Backup-Datei (z.B. 'test.bak')"}
            }
        }
    ]
    
    return jsonify({"tools": tools})

@api_bp.route('/execute_sql', methods=['POST'])
def execute_sql():
    """Führt eine SQL-Abfrage aus"""
    try:
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({"error": "SQL-Abfrage fehlt"}), 400
        
        query = data['query']
        database = data.get('database')  # Optionaler Parameter für die Datenbank
        
        if database:
            logger.info(f"SQL-Abfrage wird in Datenbank '{database}' ausgeführt")
        
        # Führe die Abfrage mit der angegebenen Datenbank aus
        result = db_service.execute_query(query, database=database)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Fehler bei execute_sql: {str(e)}")
        return jsonify({"error": str(e)}), 500

@api_bp.route('/list_tables', methods=['POST', 'GET'])
def list_tables():
    """Listet alle Tabellen auf"""
    try:
        database = None
        if request.method == 'POST':
            data = request.get_json() or {}
            database = data.get('database')
        
        tables = db_service.list_tables(database)
        return jsonify({"tables": tables})
        
    except Exception as e:
        logger.error(f"Fehler bei list_tables: {str(e)}")
        return jsonify({"error": str(e)}), 500

@api_bp.route('/describe_table', methods=['POST'])
def describe_table():
    """Beschreibt eine Tabelle"""
    try:
        data = request.get_json()
        logger.info(f"Eingehende Anfrage an describe_table: {data}")
        
        if not data:
            logger.error("Keine JSON-Daten in der Anfrage gefunden")
            return jsonify({"error": "Keine Daten übermittelt"}), 400
            
        if 'tableName' not in data:
            logger.error(f"Parameter 'tableName' fehlt in der Anfrage: {data}")
            return jsonify({"error": "Tabellenname fehlt"}), 400
        
        table_name = data['tableName']
        database = data.get('database')  # Optionaler Parameter für die Datenbank
        
        if database:
            logger.info(f"Tabellenbeschreibung für '{table_name}' in Datenbank '{database}'")
            # Wechsle zuerst die Datenbank
            db_result = db_service.change_database(database)
            if not db_result.get('success'):
                return jsonify(db_result), 400
        
        # Beschreibe die Tabelle
        result = db_service.describe_table(table_name)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Fehler bei describe_table: {str(e)}")
        return jsonify({"error": str(e)}), 500

@api_bp.route('/list_databases', methods=['POST', 'GET'])
def list_databases():
    """Listet alle Datenbanken auf"""
    try:
        databases = db_service.list_databases()
        return jsonify({"databases": databases})
        
    except Exception as e:
        logger.error(f"Fehler bei list_databases: {str(e)}")
        return jsonify({"error": str(e)}), 500

@api_bp.route('/change_database', methods=['POST'])
def change_database():
    """Wechselt die aktive Datenbank"""
    try:
        data = request.get_json()
        if not data or 'database' not in data:
            return jsonify({"error": "Datenbankname fehlt"}), 400
        
        database_name = data['database']
        result = db_service.change_database(database_name)
        
        if result.get('success'):
            logger.info(f"Datenbank erfolgreich gewechselt zu: {database_name}")
            return jsonify(result)
        else:
            logger.error(f"Fehler beim Wechseln der Datenbank: {result.get('error')}")
            return jsonify(result), 400
        
    except Exception as e:
        logger.error(f"Fehler bei change_database: {str(e)}")
        return jsonify({"error": str(e)}), 500

@api_bp.route('/check_upsert_data', methods=['POST'])
def check_upsert_data():
    """Prüft, ob ein Datensatz existiert und gibt zurück, ob ein Update oder Insert durchgeführt werden sollte"""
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
        }), 500

@api_bp.route('/upsert_data', methods=['POST'])
def upsert_data():
    """Führt eine Upsert-Operation (Update oder Insert) basierend auf den übergebenen Daten durch.
    
    Erwartet ein JSON-Objekt mit folgenden Feldern:
    - table: Name der Tabelle
    - database: (Optional) Name der Datenbank
    - search_fields: Dictionary mit Suchfeldern und -werten
    - update_fields: Dictionary mit zu aktualisierenden Feldern
    - key_fields: Liste der Schlüsselfelder
    - identity_columns: (Optional) Liste der Identity-Spalten
    - operation: Art der Operation ('update', 'insert' oder 'upsert')
    
    Gibt ein JSON-Objekt mit dem Ergebnis der Operation zurück.
    """
    try:
        data = request.get_json()
        
        # Validiere die erforderlichen Parameter
        if not data:
            return jsonify({"success": False, "error": "Keine Daten übermittelt"}), 400
            
        # Extrahiere die Parameter aus dem Request
        table = data.get('table')
        database = data.get('database', current_app.config['DEFAULT_DATABASE'])
        search_fields = data.get('search_fields', {})
        update_fields = data.get('update_fields', {})
        key_fields = data.get('key_fields', [])
        identity_columns = data.get('identity_columns', [])
        operation = data.get('operation', 'upsert')
        
        # Prüfe, ob die erforderlichen Parameter vorhanden sind
        if not table:
            return jsonify({"success": False, "error": "Tabelle nicht angegeben"}), 400
        
        if not key_fields:
            return jsonify({"success": False, "error": "Schlüsselfelder nicht angegeben"}), 400
            
        # Prüfe, ob der Datensatz bereits existiert
        exists = False
        rows = None
        combined_fields = {}
        
        if search_fields:
            # Prüfe, ob der Datensatz mit den angegebenen Suchfeldern existiert
            exists, rows = upsert_service.check_record_exists(table, search_fields, database)
            logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")
            
        # Kombiniere Suchfelder und Update-Felder für Insert-Operationen
        if operation == 'insert' or (operation == 'upsert' and not exists):
            combined_fields = {**search_fields, **update_fields}
        
        valid_types = True
        type_errors = {}
        
        # Wenn es sich um einen Insert handelt, validiere Pflichtfelder und Datentypen
        if operation == 'insert' or (operation == 'upsert' and not exists):
            logger.info(f"INSERT-Operation für {table} wird durchgeführt")
            
            # Validiere Pflichtfelder
            valid_fields, missing_required = upsert_service.validate_required_fields(table, combined_fields, database)
            if not valid_fields:
                return jsonify({
                    "success": False, 
                    "error": f"Fehlende Pflichtfelder für INSERT: {', '.join(missing_required)}",
                    "missing_fields": missing_required,
                    "type_errors": {},
                    "operation": "insert",
                    "operation_code": 2,
                    "table": table
                }), 400
            
            # Validiere Datentypen
            valid_types, type_errors = upsert_service.validate_field_types(table, combined_fields, database)
            if not valid_types:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültige Datentypen: {', '.join([f'{k}: {v}' for k, v in type_errors.items()])}",
                    "type_errors": type_errors,
                    "missing_fields": [],
                    "operation": "insert",
                    "operation_code": 2,
                    "table": table
                }), 400
        
        # Wenn es sich um ein Update handelt, validiere die Datentypen
        elif operation == 'update' or (operation == 'upsert' and exists):
            logger.info(f"UPDATE-Operation für {table} wird durchgeführt")
            
            # Validiere nur die Datentypen für Update-Operationen
            valid_types, type_errors = upsert_service.validate_field_types(table, update_fields, database)
            if not valid_types:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültige Datentypen für UPDATE: {', '.join([f'{k}: {v}' for k, v in type_errors.items()])}",
                    "type_errors": type_errors,
                    "missing_fields": [],
                    "operation": "update",
                    "operation_code": 1,
                    "table": table
                }), 400
        
        # Wenn die Validierung erfolgreich war, führe die eigentliche Upsert-Operation durch
        result = upsert_service.upsert_data(
            table=table,
            search_fields=search_fields,
            update_fields=update_fields,
            key_fields=key_fields,
            database=database,
            identity_columns=identity_columns
        )
        
        # Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind
        if 'missing_fields' not in result:
            result['missing_fields'] = []
        if 'type_errors' not in result:
            result['type_errors'] = {}
        
        # Stelle sicher, dass success immer in der Antwort enthalten ist
        if 'success' not in result:
            result['success'] = True
            
        if not result.get('success'):
            logger.warning(f"Validierungsfehler: {result.get('error')}")
            return jsonify(result), 400
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Fehler bei upsert_data: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "missing_fields": [],
            "type_errors": {}
        }), 500


@api_bp.route('/backup_database', methods=['POST'])
def backup_database():
    """Erstellt ein Backup einer Datenbank
    
    Erwartet ein JSON-Objekt mit folgenden Feldern:
    - database: Name der zu sichernden Datenbank
    - backup_path: Pfad, an dem das Backup gespeichert werden soll (z.B. 'P:\')
    - backup_filename: Name der Backup-Datei (z.B. 'test.bak')
    
    Gibt ein JSON-Objekt mit dem Ergebnis der Operation zurück.
    """
    try:
        data = request.get_json()
        
        # Validiere die erforderlichen Parameter
        if not data:
            return jsonify({"success": False, "error": "Keine Daten übermittelt"}), 400
            
        required_fields = ['database', 'backup_path', 'backup_filename']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({"success": False, "error": f"Folgende Felder fehlen: {', '.join(missing_fields)}"}), 400
        
        # Extrahiere die Parameter
        database_name = data['database']
        backup_path = data['backup_path']
        backup_filename = data['backup_filename']
        
        # Prüfe, ob die Datei eine .bak-Erweiterung hat
        if not backup_filename.lower().endswith('.bak'):
            backup_filename += '.bak'
            logger.info(f"Backup-Dateiname wurde um .bak-Erweiterung ergänzt: {backup_filename}")
        
        # Führe das Backup durch
        result = db_service.backup_database(
            database_name=database_name,
            backup_path=backup_path,
            backup_filename=backup_filename
        )
        
        if result.get('success'):
            logger.info(f"Backup der Datenbank '{database_name}' erfolgreich erstellt: {result['backup_path']}")
            return jsonify(result)
        else:
            logger.warning(f"Backup der Datenbank '{database_name}' fehlgeschlagen: {result.get('error')}")
            return jsonify(result), 400
            
    except Exception as e:
        error_msg = f"Fehler bei backup_database: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return jsonify({"success": False, "error": error_msg}), 500

"""
API-Endpunkte für externe Tools
"""
import logging
from flask import Blueprint, request, jsonify
from services.database_service import db_service

logger = logging.getLogger(__name__)
tools_bp = Blueprint('tools', __name__, url_prefix='/tools')

@tools_bp.route('/execute_sql', methods=['POST'])
def execute_sql():
    """
    Führt eine SQL-Abfrage aus und gibt das Ergebnis im MCP-Format zurück
    
    Erwartet ein JSON-Objekt mit:
    - sql: Die SQL-Abfrage
    - database: (Optional) Die zu verwendende Datenbank
    
    Gibt ein MCP-Format-Objekt zurück:
    {
        "content": [
            {
                "text": "JSON-String mit dem Ergebnis"
            }
        ]
    }
    """
    try:
        data = request.get_json()
        if not data or 'sql' not in data:
            return jsonify({"error": "SQL-Abfrage fehlt"}), 400
        
        query = data['sql']
        database = data.get('database')
        
        if database:
            logger.info(f"SQL-Abfrage wird in Datenbank '{database}' ausgeführt")
        
        # Führe die Abfrage mit der angegebenen Datenbank aus
        result = db_service.execute_query(query, database=database)
        
        # Konvertiere das Ergebnis in das MCP-Format
        import json
        mcp_result = {
            "content": [
                {
                    "text": json.dumps(result)
                }
            ]
        }
        
        return jsonify(mcp_result)
        
    except Exception as e:
        logger.error(f"Fehler bei tools/execute_sql: {str(e)}")
        error_result = {
            "content": [
                {
                    "text": json.dumps({
                        "success": False,
                        "error": str(e)
                    })
                }
            ]
        }
        return jsonify(error_result), 500

@tools_bp.route('/change_database', methods=['POST'])
def change_database():
    """
    Wechselt die aktive Datenbank und gibt das Ergebnis im MCP-Format zurück
    
    Erwartet ein JSON-Objekt mit:
    - database: Der Name der Datenbank
    
    Gibt ein MCP-Format-Objekt zurück:
    {
        "content": [
            {
                "text": "JSON-String mit dem Ergebnis"
            }
        ]
    }
    """
    try:
        data = request.get_json()
        if not data or 'database' not in data:
            return jsonify({"error": "Datenbankname fehlt"}), 400
        
        database_name = data['database']
        result = db_service.change_database(database_name)
        
        # Konvertiere das Ergebnis in das MCP-Format
        import json
        mcp_result = {
            "content": [
                {
                    "text": json.dumps(result)
                }
            ]
        }
        
        return jsonify(mcp_result)
        
    except Exception as e:
        logger.error(f"Fehler bei tools/change_database: {str(e)}")
        error_result = {
            "content": [
                {
                    "text": json.dumps({
                        "success": False,
                        "error": str(e)
                    })
                }
            ]
        }
        return jsonify(error_result), 500

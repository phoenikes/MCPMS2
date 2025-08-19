"""
API-Endpunkte für die Datenbankschema-Analyse

Diese Endpunkte ermöglichen die Analyse der Struktur einer MS SQL Server-Datenbank
und geben Informationen über Tabellen, Felder, Datentypen und Beziehungen zurück.
"""
import logging
from flask import Blueprint, request, jsonify
from services.database_schema_service import DatabaseSchemaService
from services.database_service import db_service

logger = logging.getLogger(__name__)
schema_bp = Blueprint('schema', __name__)

# Erstelle eine Instanz des DatabaseSchemaService
schema_service = DatabaseSchemaService(db_service)

@schema_bp.route('/api/schema/analyze', methods=['POST'])
def analyze_database():
    """
    Analysiert die Struktur einer Datenbank und gibt alle Informationen als JSON zurück
    
    Request-Body:
    {
        "database": "Name der Datenbank",
        "table": "Optional: Name einer spezifischen Tabelle"
    }
    
    Returns:
        JSON mit Informationen über Tabellen, Felder, Datentypen und Beziehungen
    """
    try:
        data = request.get_json()
        
        if not data or "database" not in data:
            return jsonify({
                "success": False,
                "error": "Parameter 'database' fehlt im Request-Body"
            }), 400
        
        database_name = data["database"]
        table_name = data.get("table")  # Optional
        
        if table_name:
            logger.info(f"Analysiere Tabelle {table_name} in Datenbank {database_name}")
        else:
            logger.info(f"Analysiere vollständige Datenbankstruktur für: {database_name}")
        
        # Datenbankschema abrufen
        schema = schema_service.get_database_schema(database_name, table_name)
        
        return jsonify({
            "success": True,
            "database": database_name,
            "table": table_name,
            "schema": schema
        })
        
    except Exception as e:
        error_msg = f"Fehler bei der Datenbankschema-Analyse: {str(e)}"
        logger.error(error_msg)
        return jsonify({
            "success": False,
            "error": error_msg
        }), 500

@schema_bp.route('/api/schema/tables', methods=['POST'])
def get_tables_with_details():
    """
    Gibt eine Liste aller Tabellen mit Details zurück
    
    Request-Body:
    {
        "database": "Name der Datenbank"
    }
    
    Returns:
        JSON mit Tabellenliste und Details
    """
    try:
        data = request.get_json()
        
        if not data or "database" not in data:
            return jsonify({
                "success": False,
                "error": "Parameter 'database' fehlt im Request-Body"
            }), 400
        
        database_name = data["database"]
        logger.info(f"Rufe Tabellenliste mit Details für Datenbank ab: {database_name}")
        
        # Datenbankschema abrufen
        schema = schema_service.get_database_schema(database_name)
        
        # Vereinfachte Tabellenübersicht erstellen
        tables_overview = []
        for table in schema["tables"]:
            tables_overview.append({
                "name": table["name"],
                "schema": table["schema"],
                "column_count": len(table["columns"]),
                "primary_keys": [pk["COLUMN_NAME"] for pk in table["primary_keys"]],
                "foreign_keys_count": len(table["foreign_keys"]),
                "identity_columns": [ic["COLUMN_NAME"] for ic in table["identity_columns"]],
                "required_columns_count": len(table.get("required_columns", {}).get("required", [])),
                "optional_columns_count": len(table.get("required_columns", {}).get("optional", []))
            })
        
        return jsonify({
            "success": True,
            "database": database_name,
            "tables": tables_overview
        })
        
    except Exception as e:
        error_msg = f"Fehler beim Abrufen der Tabellenliste: {str(e)}"
        logger.error(error_msg)
        return jsonify({
            "success": False,
            "error": error_msg
        }), 500

@schema_bp.route('/api/schema/table/<table_name>', methods=['POST'])
def get_table_details(table_name):
    """
    Gibt detaillierte Informationen zu einer Tabelle zurück
    
    Request-Body:
    {
        "database": "Name der Datenbank"
    }
    
    Returns:
        JSON mit Tabellendetails
    """
    try:
        data = request.get_json()
        
        if not data or "database" not in data:
            return jsonify({
                "success": False,
                "error": "Parameter 'database' fehlt im Request-Body"
            }), 400
        
        database_name = data["database"]
        logger.info(f"Rufe Details für Tabelle {table_name} in Datenbank {database_name} ab")
        
        # Datenbankschema abrufen
        schema = schema_service.get_database_schema(database_name)
        
        # Tabelle finden
        table_info = None
        for table in schema["tables"]:
            if table["name"].lower() == table_name.lower():
                table_info = table
                break
        
        if not table_info:
            return jsonify({
                "success": False,
                "error": f"Tabelle '{table_name}' nicht gefunden in Datenbank '{database_name}'"
            }), 404
        
        return jsonify({
            "success": True,
            "database": database_name,
            "table": table_info
        })
        
    except Exception as e:
        error_msg = f"Fehler beim Abrufen der Tabellendetails: {str(e)}"
        logger.error(error_msg)
        return jsonify({
            "success": False,
            "error": error_msg
        }), 500

# MCP-Format-Endpunkt für die Datenbankschema-Analyse
@schema_bp.route('/api/schema/mcp/analyze', methods=['POST'])
def analyze_database_mcp():
    """
    Analysiert die Struktur einer Datenbank und gibt alle Informationen im MCP-Format zurück
    
    Request-Body:
    {
        "database": "Name der Datenbank",
        "table": "Optional: Name einer spezifischen Tabelle"
    }
    
    Returns:
        MCP-Format-JSON mit Informationen über Tabellen, Felder, Datentypen und Beziehungen
    """
    try:
        data = request.get_json()
        
        if not data or "database" not in data:
            return jsonify({
                "content": [
                    {
                        "text": '{"success": false, "error": "Parameter \'database\' fehlt im Request-Body"}'
                    }
                ]
            }), 400
        
        database_name = data["database"]
        table_name = data.get("table")  # Optional
        
        if table_name:
            logger.info(f"Analysiere Tabelle {table_name} in Datenbank {database_name} für MCP")
        else:
            logger.info(f"Analysiere vollständige Datenbankstruktur für MCP: {database_name}")
        
        # Datenbankschema abrufen
        schema = schema_service.get_database_schema(database_name, table_name)
        
        # Ergebnis im MCP-Format zurückgeben
        result = {
            "success": True,
            "database": database_name,
            "table": table_name,
            "schema": schema
        }
        
        return jsonify({
            "content": [
                {
                    "text": jsonify(result).get_data(as_text=True)
                }
            ]
        })
        
    except Exception as e:
        error_msg = f"Fehler bei der Datenbankschema-Analyse für MCP: {str(e)}"
        logger.error(error_msg)
        return jsonify({
            "content": [
                {
                    "text": f'{{"success": false, "error": "{error_msg}"}}'
                }
            ]
        }), 500

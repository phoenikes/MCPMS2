"""
Upsert-Service für die MSSQL-API

Dieser Service bietet Funktionen für die Upsert-Operation (Update oder Insert)
basierend auf der Existenz eines Datensatzes in der Datenbank.
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
from services.database_service import db_service
from services.database_schema_service import DatabaseSchemaService

logger = logging.getLogger(__name__)

class UpsertService:
    """Service für Upsert-Operationen (Update oder Insert)"""
    
    def __init__(self):
        """Initialisiert den UpsertService"""
        self.db_service = db_service
        self.schema_service = DatabaseSchemaService(db_service)
        self.logger = logging.getLogger(__name__)
    
    def validate_required_fields(self, table: str, fields: Dict[str, Any], database: str = None) -> Tuple[bool, List[str]]:
        """
        Prüft, ob alle Pflichtfelder in den übergebenen Daten vorhanden sind
        
        Args:
            table: Name der Tabelle
            fields: Dictionary mit Feldern und Werten
            database: Optional, Name der Datenbank
            
        Returns:
            Tuple mit:
            - bool: True, wenn alle Pflichtfelder vorhanden sind
            - List[str]: Liste der fehlenden Pflichtfelder
        """
        if database:
            self.db_service.change_database(database)
        
        # Hole Tabellenstruktur mit Pflichtfeldern
        schema = self.schema_service.get_database_schema(database or self.db_service.database, table)
        
        if not schema["tables"]:
            self.logger.error(f"Tabelle {table} nicht gefunden")
            return False, [f"Tabelle {table} nicht gefunden"]
        
        table_info = schema["tables"][0]
        required_columns = table_info["required_columns"]["required"]
        
        # Prüfe, ob Identity-Spalten vorhanden sind
        identity_columns = [col["COLUMN_NAME"] for col in table_info["identity_columns"]]
        
        # Entferne Identity-Spalten aus den Pflichtfeldern, da diese automatisch generiert werden
        required_non_identity = [col for col in required_columns if col not in identity_columns]
        
        # Prüfe, ob alle Pflichtfelder vorhanden sind
        field_keys = list(fields.keys())
        missing_fields = [field for field in required_non_identity if field not in field_keys]
        
        return len(missing_fields) == 0, missing_fields
    
    def validate_field_types(self, table: str, fields: Dict[str, Any], database: str = None) -> Tuple[bool, Dict[str, str]]:
        """
        Prüft, ob die Datentypen der übergebenen Felder korrekt sind
        
        Args:
            table: Name der Tabelle
            fields: Dictionary mit Feldern und Werten
            database: Optional, Name der Datenbank
            
        Returns:
            Tuple mit:
            - bool: True, wenn alle Datentypen korrekt sind
            - Dict[str, str]: Dictionary mit Feldnamen und Fehlermeldungen
        """
        if database:
            self.db_service.change_database(database)
        
        # Hole Tabellenstruktur mit Spalteninformationen
        schema = self.schema_service.get_database_schema(database or self.db_service.database, table)
        
        if not schema["tables"]:
            self.logger.error(f"Tabelle {table} nicht gefunden")
            return False, {f"Tabelle {table} nicht gefunden": ""}
        
        table_info = schema["tables"][0]
        columns = table_info["columns"]
        
        # Erstelle Dictionary mit Spaltenname -> Datentyp
        column_types = {col["COLUMN_NAME"]: col["DATA_TYPE"] for col in columns}
        
        # Prüfe Datentypen
        type_errors = {}
        
        for field, value in fields.items():
            if field in column_types:
                data_type = column_types[field]
                
                # Prüfe Datentyp
                if not self._is_valid_type(value, data_type):
                    type_errors[field] = f"Ungültiger Datentyp für Feld '{field}'. Erwartet: {data_type}, Erhalten: {type(value).__name__}"
            else:
                type_errors[field] = f"Feld '{field}' existiert nicht in der Tabelle {table}"
        
        return len(type_errors) == 0, type_errors
    
    def _is_valid_type(self, value: Any, data_type: str) -> bool:
        """
        Prüft, ob ein Wert dem angegebenen SQL-Datentyp entspricht
        
        Args:
            value: Der zu prüfende Wert
            data_type: SQL-Datentyp als String
            
        Returns:
            bool: True, wenn der Wert dem Datentyp entspricht
        """
        # Null-Werte sind für alle Datentypen gültig (Nullability wird separat geprüft)
        if value is None:
            return True
        
        # Prüfe Datentyp
        if data_type.lower() in ['char', 'varchar', 'nvarchar', 'text', 'ntext']:
            return isinstance(value, str)
        elif data_type.lower() in ['int', 'bigint', 'smallint', 'tinyint']:
            return isinstance(value, int)
        elif data_type.lower() in ['decimal', 'numeric', 'float', 'real']:
            return isinstance(value, (int, float))
        elif data_type.lower() in ['bit']:
            return isinstance(value, bool) or (isinstance(value, int) and value in [0, 1])
        elif data_type.lower() in ['date', 'datetime', 'datetime2', 'smalldatetime']:
            # Hier könnte eine genauere Prüfung erfolgen, aber Strings werden oft als Datum übergeben
            return isinstance(value, (str, int, float))
        else:
            # Für unbekannte Datentypen geben wir True zurück
            return True
    
    def check_record_exists(self, table: str, search_fields: Dict[str, Any], database: str = None) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Prüft, ob ein Datensatz mit den angegebenen Suchkriterien existiert
        
        Args:
            table: Name der Tabelle
            search_fields: Dictionary mit Suchfeldern und -werten
            database: Optional, Name der Datenbank
            
        Returns:
            Tuple mit:
            - bool: True, wenn der Datensatz existiert
            - List[Dict[str, Any]]: Liste der gefundenen Datensätze
        """
        if database:
            self.db_service.change_database(database)
        
        # Erstelle WHERE-Klausel
        where_conditions = []
        params = {}
        
        for field, value in search_fields.items():
            if value is None:
                where_conditions.append(f"{field} IS NULL")
            else:
                where_conditions.append(f"{field} = :{field}")
                params[field] = value
        
        # Wenn keine Suchfelder angegeben wurden, geben wir zurück, dass kein Datensatz existiert
        if not search_fields:
            self.logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")
            return False, []
        
        # Entferne doppelte Prüfung
        if not where_conditions:
            self.logger.warning(f"Keine gültigen Suchbedingungen für {table} gefunden, gehe von INSERT aus")
            return False, []
        
        if not where_conditions:
            self.logger.warning(f"Keine gültigen Suchbedingungen für {table} gefunden, gehe von INSERT aus")
            return False, []
        
        where_clause = " AND ".join(where_conditions)
        
        # Erstelle und führe Query aus
        query = f"SELECT * FROM {table} WHERE {where_clause}"
        result = self.db_service.execute_query(query, params, database)
        
        if result["success"]:
            rows = result.get("rows", [])
            return len(rows) > 0, rows
        else:
            self.logger.error(f"Fehler bei der Prüfung, ob der Datensatz existiert: {result.get('error')}")
            return False, []
    
    def upsert_data(self, table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], 
                   key_fields: List[str], database: str = None, identity_columns: List[str] = None) -> Dict[str, Any]:
        """
        Führt eine Upsert-Operation durch (Update, wenn der Datensatz existiert, sonst Insert)
        
        Args:
            table: Name der Tabelle
            search_fields: Dictionary mit Suchfeldern und -werten
            update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
            key_fields: Liste der Schlüsselfelder für die Suche
            database: Optional, Name der Datenbank
            identity_columns: Optional, Liste der Identity-Spalten
            
        Returns:
            Dictionary mit Informationen zur durchgeführten Operation
        """
        if database:
            self.db_service.change_database(database)
        
        # Prüfe, ob der Datensatz existiert
        exists, rows = self.check_record_exists(table, search_fields, database)
        self.logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")
        
        if exists:
            # UPDATE durchführen
            return self._perform_update(table, search_fields, update_fields, database)
        else:
            # Validiere Pflichtfelder für INSERT
            combined_fields = {**search_fields, **update_fields}
            valid_fields, missing_fields = self.validate_required_fields(table, combined_fields, database)
            
            if not valid_fields:
                return {
                    "success": False,
                    "operation": "insert",
                    "error": f"Fehlende Pflichtfelder: {', '.join(missing_fields)}"
                }
            
            # Validiere Datentypen
            valid_types, type_errors = self.validate_field_types(table, combined_fields, database)
            
            if not valid_types:
                return {
                    "success": False,
                    "operation": "insert",
                    "error": f"Ungültige Datentypen: {type_errors}"
                }
            
            # INSERT durchführen
            return self._perform_insert(table, search_fields, update_fields, identity_columns, database)
    
    def _perform_update(self, table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], database: str = None) -> Dict[str, Any]:
        """
        Führt ein UPDATE durch
        
        Args:
            table: Name der Tabelle
            search_fields: Dictionary mit Suchfeldern und -werten
            update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
            database: Optional, Name der Datenbank
            
        Returns:
            Dictionary mit Informationen zur durchgeführten Operation
        """
        # Erstelle SET-Klausel
        set_clauses = []
        params = {}
        
        for field, value in update_fields.items():
            set_clauses.append(f"{field} = :{field}_update")
            params[f"{field}_update"] = value
        
        # Erstelle WHERE-Klausel
        where_conditions = []
        
        for field, value in search_fields.items():
            if value is None:
                where_conditions.append(f"{field} IS NULL")
            else:
                where_conditions.append(f"{field} = :{field}_search")
                params[f"{field}_search"] = value
        
        set_clause = ", ".join(set_clauses)
        where_clause = " AND ".join(where_conditions)
        
        # Erstelle und führe Query aus
        query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
        result = self.db_service.execute_query(query, params, database)
        
        if result["success"]:
            # Hole aktualisierte Daten
            exists, rows = self.check_record_exists(table, search_fields, database)
            
            return {
                "success": True,
                "operation": "update",
                "operation_code": 1,
                "table": table,
                "affected_rows": result.get("rowsAffected", 0),
                "result": rows
            }
        else:
            return {
                "success": False,
                "operation": "update",
                "error": result.get("error")
            }
    
    def _perform_insert(self, table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], 
                       identity_columns: List[str] = None, database: str = None) -> Dict[str, Any]:
        """
        Führt ein INSERT durch
        
        Args:
            table: Name der Tabelle
            search_fields: Dictionary mit Suchfeldern und -werten
            update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
            identity_columns: Optional, Liste der Identity-Spalten
            database: Optional, Name der Datenbank
            
        Returns:
            Dictionary mit Informationen zur durchgeführten Operation
        """
        # Kombiniere search_fields und update_fields für den Insert
        insert_fields = {**search_fields, **update_fields}
        
        # Entferne Identity-Spalten aus den Insert-Feldern, wenn vorhanden
        if identity_columns:
            for col in identity_columns:
                if col in insert_fields:
                    del insert_fields[col]
        
        # Erstelle INSERT-Anweisung
        field_names = list(insert_fields.keys())
        placeholders = [f":{field}" for field in field_names]
        params = {field: insert_fields[field] for field in field_names}
        
        fields_str = ", ".join(field_names)
        placeholders_str = ", ".join(placeholders)
        
        # Erstelle und führe Query aus
        query = f"INSERT INTO {table} ({fields_str}) VALUES ({placeholders_str})"
        result = self.db_service.execute_query(query, params, database)
        
        if result["success"]:
            return {
                "success": True,
                "operation": "insert",
                "operation_code": 2,
                "table": table,
                "affected_rows": result.get("rowsAffected", 0),
                "result": []
            }
        else:
            return {
                "success": False,
                "operation": "insert",
                "error": result.get("error")
            }


# Globale Instanz
upsert_service = UpsertService()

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
        
        # Prüfe, ob alle Pflichtfelder vorhanden sind und ob die Werte nicht None oder leere Strings sind
        field_keys = list(fields.keys())
        missing_fields = []
        
        for field in required_non_identity:
            # Prüfe, ob das Feld vorhanden ist
            if field not in field_keys:
                missing_fields.append(field)
            # Prüfe, ob der Wert nicht None oder ein leerer String ist
            elif fields[field] is None:
                missing_fields.append(field)
            elif isinstance(fields[field], str) and fields[field].strip() == '':
                missing_fields.append(field)
        
        # Logge die fehlenden Pflichtfelder
        if missing_fields:
            self.logger.warning(f"Fehlende Pflichtfelder für Tabelle {table}: {', '.join(missing_fields)}")
        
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
        column_names = list(column_types.keys())
        
        # Prüfe Datentypen
        type_errors = {}
        invalid_fields = []
        
        for field, value in fields.items():
            if field in column_types:
                data_type = column_types[field]
                
                # Prüfe Datentyp
                if not self._is_valid_type(value, data_type):
                    error_msg = f"Ungültiger Datentyp für Feld '{field}'. Erwartet: {data_type}, Erhalten: {type(value).__name__}"
                    if isinstance(value, str):
                        error_msg += f", Wert: '{value}'"
                    else:
                        error_msg += f", Wert: {value}"
                    type_errors[field] = error_msg
            else:
                invalid_fields.append(field)
                type_errors[field] = f"Feld '{field}' existiert nicht in der Tabelle {table}"
                
                # Versuche, ähnliche Feldnamen zu finden (für Tippfehler)
                similar_fields = [col for col in column_names if col.lower() == field.lower()]
                if similar_fields:
                    type_errors[field] += f". Möglicherweise meinten Sie: {similar_fields[0]} (Groß-/Kleinschreibung beachten)"
        
        # Logge die ungültigen Felder
        if invalid_fields:
            self.logger.warning(f"Ungültige Felder für Tabelle {table}: {', '.join(invalid_fields)}")
            
        # Logge die Typfehler
        if type_errors:
            self.logger.warning(f"Typfehler für Tabelle {table}: {type_errors}")
        
        return len(type_errors) == 0, type_errors
    
    def _is_valid_type(self, value: Any, data_type: str) -> bool:
        """
        Prüft, ob ein Wert dem angegebenen SQL-Datentyp entspricht oder konvertiert werden kann
        
        Args:
            value: Der zu prüfende Wert
            data_type: SQL-Datentyp als String
            
        Returns:
            bool: True, wenn der Wert dem Datentyp entspricht oder konvertiert werden kann
        """
        # Null-Werte sind für alle Datentypen gültig (Nullability wird separat geprüft)
        if value is None:
            return True
            
        # Leere Strings werden als NULL behandelt
        if isinstance(value, str) and value.strip() == '':
            return True
        
        # Prüfe Datentyp mit Konvertierungsversuchen
        try:
            if data_type.lower() in ['char', 'varchar', 'nvarchar', 'text', 'ntext']:
                # Alle Werte können in Strings konvertiert werden
                return True
                
            elif data_type.lower() in ['int', 'bigint', 'smallint', 'tinyint']:
                # Prüfe, ob der Wert ein Integer ist oder zu einem konvertiert werden kann
                if isinstance(value, int):
                    return True
                elif isinstance(value, str):
                    # Versuche, den String in einen Integer zu konvertieren
                    try:
                        int(value)
                        return True
                    except ValueError:
                        return False
                elif isinstance(value, float):
                    # Prüfe, ob die Float-Zahl einen ganzzahligen Wert hat
                    return value.is_integer()
                return False
                
            elif data_type.lower() in ['decimal', 'numeric', 'float', 'real']:
                # Prüfe, ob der Wert eine Zahl ist oder zu einer konvertiert werden kann
                if isinstance(value, (int, float)):
                    return True
                elif isinstance(value, str):
                    # Versuche, den String in eine Zahl zu konvertieren
                    try:
                        float(value)
                        return True
                    except ValueError:
                        return False
                return False
                
            elif data_type.lower() in ['bit']:
                # Prüfe, ob der Wert ein Boolean ist oder zu einem konvertiert werden kann
                if isinstance(value, bool):
                    return True
                elif isinstance(value, int) and value in [0, 1]:
                    return True
                elif isinstance(value, str):
                    # Prüfe auf gültige String-Repräsentationen für Boolean
                    value_lower = value.lower()
                    return value_lower in ['true', 'false', '1', '0', 'ja', 'nein', 'yes', 'no']
                return False
                
            elif data_type.lower() in ['date', 'datetime', 'datetime2', 'smalldatetime']:
                # Bei Datumsfeldern akzeptieren wir Strings und versuchen nicht zu konvertieren,
                # da die genaue Formatierung vom SQL-Server abhängt
                return isinstance(value, (str, int, float))
                
            else:
                # Für unbekannte Datentypen geben wir True zurück
                self.logger.warning(f"Unbekannter Datentyp: {data_type}, akzeptiere Wert ohne Prüfung")
                return True
                
        except Exception as e:
            self.logger.error(f"Fehler bei der Typprüfung für {value} als {data_type}: {str(e)}")
            return False
    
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
        try:
            if database:
                self.db_service.change_database(database)
            
            # Wenn keine Suchfelder angegeben wurden, geben wir zurück, dass kein Datensatz existiert
            if not search_fields:
                self.logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")
                return False, []
                
            # Prüfe, ob die Tabelle existiert und hole die Spalteninformationen
            schema = self.schema_service.get_database_schema(database or self.db_service.database, table)
            if not schema["tables"]:
                self.logger.error(f"Tabelle {table} nicht gefunden")
                return False, []
                
            table_info = schema["tables"][0]
            column_names = [col["COLUMN_NAME"] for col in table_info["columns"]]
            
            # Erstelle WHERE-Klausel mit Prüfung auf gültige Spaltennamen
            where_conditions = []
            params = {}
            invalid_fields = []
            
            for field, value in search_fields.items():
                # Prüfe, ob das Feld in der Tabelle existiert
                if field in column_names:
                    if value is None:
                        where_conditions.append(f"{field} IS NULL")
                    else:
                        where_conditions.append(f"{field} = :{field}")
                        params[field] = value
                else:
                    invalid_fields.append(field)
                    # Prüfe auf ähnliche Feldnamen (Groß-/Kleinschreibung)
                    similar_fields = [col for col in column_names if col.lower() == field.lower()]
                    if similar_fields:
                        self.logger.warning(f"Feld '{field}' existiert nicht in Tabelle {table}, möglicherweise gemeint: {similar_fields[0]}")
                    else:
                        self.logger.warning(f"Feld '{field}' existiert nicht in Tabelle {table}")
            
            # Wenn ungültige Felder gefunden wurden, logge diese
            if invalid_fields:
                self.logger.warning(f"Folgende Suchfelder existieren nicht in der Tabelle {table}: {', '.join(invalid_fields)}")
            
            # Wenn keine gültigen Suchbedingungen vorhanden sind, gehen wir von INSERT aus
            if not where_conditions:
                self.logger.warning(f"Keine gültigen Suchbedingungen für {table} gefunden, gehe von INSERT aus")
                return False, []
            
            where_clause = " AND ".join(where_conditions)
            
            # Erstelle und führe Query aus
            query = f"SELECT * FROM {table} WHERE {where_clause}"
            self.logger.info(f"Ausführung der Abfrage: {query} mit Parametern: {params}")
            
            result = self.db_service.execute_query(query, params, database)
            
            if result and isinstance(result, dict) and result.get("success"):
                rows = result.get("rows", [])
                if rows is None:
                    rows = []
                exists = len(rows) > 0
                self.logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows)}")
                return exists, rows
            else:
                error_msg = result.get('error') if isinstance(result, dict) else "Unbekannter Fehler"
                self.logger.error(f"Fehler bei der Prüfung, ob der Datensatz existiert: {error_msg}")
                return False, []
        except Exception as e:
            self.logger.error(f"Exception bei der Prüfung, ob der Datensatz existiert: {str(e)}")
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
        try:
            if database:
                self.db_service.change_database(database)
                
            # Prüfe, ob die Tabelle existiert
            schema = self.schema_service.get_database_schema(database or self.db_service.database, table)
            if not schema["tables"]:
                self.logger.error(f"Tabelle {table} nicht gefunden")
                return {
                    "success": False,
                    "operation": "unknown",
                    "error": f"Tabelle {table} nicht gefunden"
                }
            
            # Wenn keine Suchfelder angegeben wurden, gehen wir direkt davon aus, dass es ein INSERT ist
            if not search_fields:
                self.logger.info(f"Keine Suchfelder für {table} angegeben, gehe von INSERT aus")
                exists = False
                rows = []
            else:
                # Prüfe, ob der Datensatz existiert
                exists, rows = self.check_record_exists(table, search_fields, database)
                self.logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows) if rows else 0}")
            
            if exists:
                # UPDATE durchführen
                return self._perform_update(table, search_fields, update_fields, database)
            else:
                # Validiere Pflichtfelder für INSERT
                combined_fields = {**search_fields, **update_fields}
                
                # Entferne Identity-Spalten aus den Pflichtfeldern, da diese automatisch generiert werden
                if identity_columns:
                    for col in identity_columns:
                        if col in combined_fields:
                            del combined_fields[col]
                
                valid_fields, missing_fields = self.validate_required_fields(table, combined_fields, database)
                
                if not valid_fields:
                    error_msg = f"Fehlende Pflichtfelder: {', '.join(missing_fields)}"
                    self.logger.error(f"INSERT fehlgeschlagen: {error_msg}")
                    return {
                        "success": False,
                        "operation": "insert",
                        "error": error_msg,
                        "missing_fields": missing_fields
                    }
                
                # Validiere Datentypen
                valid_types, type_errors = self.validate_field_types(table, combined_fields, database)
                
                if not valid_types:
                    error_msg = f"Ungültige Datentypen: {', '.join([f'{k}: {v}' for k, v in type_errors.items()])}"
                    self.logger.error(f"INSERT fehlgeschlagen: {error_msg}")
                    return {
                        "success": False,
                        "operation": "insert",
                        "error": error_msg,
                        "type_errors": type_errors
                    }
                
                # INSERT durchführen
                return self._perform_insert(table, search_fields, update_fields, identity_columns, database)
        except Exception as e:
            self.logger.error(f"Unerwarteter Fehler bei upsert_data: {str(e)}")
            return {
                "success": False,
                "operation": "unknown",
                "error": f"Unerwarteter Fehler: {str(e)}"
            }
    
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

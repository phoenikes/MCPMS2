"""
Datenbankschema-Service

Dieser Service analysiert die Struktur einer MS SQL Server-Datenbank und gibt Informationen
über Tabellen, Felder, Datentypen und Beziehungen zurück.
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
from sqlalchemy import text
from services.database_service import DatabaseService

logger = logging.getLogger(__name__)

class DatabaseSchemaService:
    """Service zur Analyse der Datenbankstruktur"""
    
    def __init__(self, db_service: DatabaseService):
        """
        Initialisiert den DatabaseSchemaService
        
        Args:
            db_service: Eine Instanz des DatabaseService
        """
        self.db_service = db_service
        self.logger = logging.getLogger(__name__)
    
    def get_database_schema(self, database_name: str, table_name: str = None) -> Dict[str, Any]:
        """
        Analysiert die Struktur einer Datenbank und gibt alle Informationen als Dictionary zurück
        
        Args:
            database_name: Name der zu analysierenden Datenbank
            table_name: Optional, Name einer spezifischen Tabelle, die analysiert werden soll
            
        Returns:
            Dictionary mit Informationen über Tabellen, Felder, Datentypen und Beziehungen
        """
        if table_name:
            self.logger.info(f"Analysiere Tabelle {table_name} in Datenbank {database_name}")
        else:
            self.logger.info(f"Analysiere vollständige Datenbankstruktur für: {database_name}")
        
        # Zur angegebenen Datenbank wechseln
        self.db_service.change_database(database_name)
        
        # Schema erstellen
        schema = {
            "database": database_name,
            "tables": []
        }
        
        # Wenn eine spezifische Tabelle angegeben wurde, nur diese analysieren
        if table_name:
            # Prüfen, ob die Tabelle existiert
            table_exists_query = """
            SELECT 
                TABLE_CATALOG,
                TABLE_SCHEMA,
                TABLE_NAME,
                TABLE_TYPE
            FROM 
                INFORMATION_SCHEMA.TABLES
            WHERE 
                TABLE_TYPE = 'BASE TABLE'
                AND TABLE_NAME = :table_name
            """
            
            result = self.db_service.execute_query(table_exists_query, {"table_name": table_name})
            
            if not result["success"] or not result["rows"]:
                self.logger.error(f"Tabelle {table_name} nicht gefunden in Datenbank {database_name}")
                return schema
            
            table = result["rows"][0]
            
            # Tabelleninformationen sammeln
            table_info = self._analyze_table(table)
            schema["tables"].append(table_info)
            
            self.logger.info(f"Analyse der Tabelle {table_name} abgeschlossen")
        else:
            # Alle Tabellen abrufen und analysieren
            tables = self._get_tables()
            
            # Für jede Tabelle Informationen sammeln
            for table in tables:
                table_info = self._analyze_table(table)
                schema["tables"].append(table_info)
            
            self.logger.info(f"Vollständige Datenbankanalyse abgeschlossen: {len(schema['tables'])} Tabellen gefunden")
        
        return schema
        
    def _analyze_table(self, table: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analysiert eine einzelne Tabelle und gibt alle Informationen als Dictionary zurück
        
        Args:
            table: Dictionary mit Tabelleninformationen aus INFORMATION_SCHEMA.TABLES
            
        Returns:
            Dictionary mit Informationen über die Tabelle
        """
        table_name = table["TABLE_NAME"]
        self.logger.info(f"Analysiere Tabelle: {table_name}")
        
        # Tabelleninformationen sammeln
        table_info = {
            "name": table_name,
            "schema": table["TABLE_SCHEMA"],
            "type": table["TABLE_TYPE"],
            "columns": self._get_columns(table_name),
            "primary_keys": self._get_primary_keys(table_name),
            "foreign_keys": self._get_foreign_keys(table_name),
            "identity_columns": self._get_identity_columns(table_name),
            "required_columns": self._get_required_columns(table_name)
        }
        
        return table_info
    
    def _get_tables(self) -> List[Dict[str, Any]]:
        """
        Ruft alle Tabellen in der aktuellen Datenbank ab
        
        Returns:
            Liste von Tabellen mit Metadaten
        """
        query = """
        SELECT 
            TABLE_CATALOG,
            TABLE_SCHEMA,
            TABLE_NAME,
            TABLE_TYPE
        FROM 
            INFORMATION_SCHEMA.TABLES
        WHERE 
            TABLE_TYPE = 'BASE TABLE'
        ORDER BY 
            TABLE_SCHEMA, TABLE_NAME
        """
        
        result = self.db_service.execute_query(query)
        if result["success"]:
            return result["rows"]
        else:
            self.logger.error(f"Fehler beim Abrufen der Tabellen: {result.get('error')}")
            return []
    
    def _get_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Ruft alle Spalten einer Tabelle ab
        
        Args:
            table_name: Name der Tabelle
            
        Returns:
            Liste von Spalten mit Metadaten
        """
        query = """
        SELECT 
            COLUMN_NAME,
            ORDINAL_POSITION,
            COLUMN_DEFAULT,
            IS_NULLABLE,
            DATA_TYPE,
            CHARACTER_MAXIMUM_LENGTH,
            NUMERIC_PRECISION,
            NUMERIC_SCALE,
            DATETIME_PRECISION
        FROM 
            INFORMATION_SCHEMA.COLUMNS
        WHERE 
            TABLE_NAME = :table_name
        ORDER BY 
            ORDINAL_POSITION
        """
        
        result = self.db_service.execute_query(query, {"table_name": table_name})
        if result["success"]:
            # Konvertiere IS_NULLABLE von 'YES'/'NO' zu Boolean
            for column in result["rows"]:
                column["IS_NULLABLE"] = column["IS_NULLABLE"] == "YES"
            return result["rows"]
        else:
            self.logger.error(f"Fehler beim Abrufen der Spalten für Tabelle {table_name}: {result.get('error')}")
            return []
    
    def _get_primary_keys(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Ruft die Primärschlüssel einer Tabelle ab
        
        Args:
            table_name: Name der Tabelle
            
        Returns:
            Liste von Primärschlüsseln mit Metadaten
        """
        query = """
        SELECT 
            tc.CONSTRAINT_NAME,
            kcu.COLUMN_NAME,
            kcu.ORDINAL_POSITION
        FROM 
            INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
        JOIN 
            INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
            ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
            AND tc.TABLE_NAME = kcu.TABLE_NAME
        WHERE 
            tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
            AND tc.TABLE_NAME = :table_name
        ORDER BY 
            kcu.ORDINAL_POSITION
        """
        
        result = self.db_service.execute_query(query, {"table_name": table_name})
        if result["success"]:
            return result["rows"]
        else:
            self.logger.error(f"Fehler beim Abrufen der Primärschlüssel für Tabelle {table_name}: {result.get('error')}")
            return []
    
    def _get_foreign_keys(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Ruft die Fremdschlüssel einer Tabelle ab
        
        Args:
            table_name: Name der Tabelle
            
        Returns:
            Liste von Fremdschlüsseln mit Metadaten
        """
        query = """
        SELECT 
            fk.name AS CONSTRAINT_NAME,
            OBJECT_NAME(fk.parent_object_id) AS TABLE_NAME,
            COL_NAME(fkc.parent_object_id, fkc.parent_column_id) AS COLUMN_NAME,
            OBJECT_NAME(fk.referenced_object_id) AS REFERENCED_TABLE_NAME,
            COL_NAME(fkc.referenced_object_id, fkc.referenced_column_id) AS REFERENCED_COLUMN_NAME
        FROM 
            sys.foreign_keys fk
        INNER JOIN 
            sys.foreign_key_columns fkc
            ON fk.OBJECT_ID = fkc.constraint_object_id
        WHERE 
            OBJECT_NAME(fk.parent_object_id) = :table_name
        """
        
        result = self.db_service.execute_query(query, {"table_name": table_name})
        if result["success"]:
            return result["rows"]
        else:
            self.logger.error(f"Fehler beim Abrufen der Fremdschlüssel für Tabelle {table_name}: {result.get('error')}")
            return []
    
    def _get_identity_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Ruft die Identity-Spalten einer Tabelle ab
        
        Args:
            table_name: Name der Tabelle
            
        Returns:
            Liste von Identity-Spalten mit Metadaten
        """
        # Korrigierte Abfrage ohne seed_value und increment_value, die in einigen MSSQL-Versionen nicht existieren
        query = """
        SELECT 
            c.name AS COLUMN_NAME,
            OBJECT_NAME(c.object_id) AS TABLE_NAME,
            t.name AS DATA_TYPE,
            c.is_identity AS IS_IDENTITY
        FROM 
            sys.columns c
        INNER JOIN 
            sys.types t ON c.user_type_id = t.user_type_id
        WHERE 
            c.is_identity = 1
            AND OBJECT_NAME(c.object_id) = :table_name
        """
        
        try:
            result = self.db_service.execute_query(query, {"table_name": table_name})
            if result["success"]:
                return result["rows"]
            else:
                self.logger.error(f"Fehler beim Abrufen der Identity-Spalten für Tabelle {table_name}: {result.get('error')}")
                return []
        except Exception as e:
            self.logger.error(f"Ausnahme beim Abrufen der Identity-Spalten für Tabelle {table_name}: {str(e)}")
            return []
    
    def _get_required_columns(self, table_name: str) -> Dict[str, List[str]]:
        """
        Ermittelt die Pflicht- und Kann-Felder einer Tabelle
        
        Args:
            table_name: Name der Tabelle
            
        Returns:
            Dictionary mit Listen von Pflicht- und Kann-Feldern
        """
        query = """
        SELECT 
            COLUMN_NAME,
            IS_NULLABLE
        FROM 
            INFORMATION_SCHEMA.COLUMNS
        WHERE 
            TABLE_NAME = :table_name
        """
        
        result = self.db_service.execute_query(query, {"table_name": table_name})
        required_fields = []
        optional_fields = []
        
        if result["success"]:
            for column in result["rows"]:
                if column["IS_NULLABLE"] == "NO":
                    required_fields.append(column["COLUMN_NAME"])
                else:
                    optional_fields.append(column["COLUMN_NAME"])
            
            return {
                "required": required_fields,
                "optional": optional_fields
            }
        else:
            self.logger.error(f"Fehler beim Ermitteln der Pflicht- und Kann-Felder für Tabelle {table_name}: {result.get('error')}")
            return {
                "required": [],
                "optional": []
            }

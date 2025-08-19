"""
Datenbankservice für SQL Server-Operationen mit SQLAlchemy 2.0
"""
import logging
import os
from typing import Dict, List, Any, Optional
from sqlalchemy import create_engine, text, MetaData, Table
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from config import get_connection_string
import sys

# Füge den Projektpfad zum Systempfad hinzu, um den Import zu ermöglichen
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from logging_config import log_database_connection, log_database_error

logger = logging.getLogger('database')

class DatabaseService:
    """Service-Klasse für Datenbankoperationen"""
    
    def __init__(self, server: str, database: str, trusted_connection: bool = True, username: str = None, password: str = None):
        """Initialisiert den Datenbankservice
        
        Args:
            server: SQL Server-Name oder -Adresse
            database: Name der Datenbank
            trusted_connection: Windows-Authentifizierung verwenden
            username: Benutzername für SQL-Authentifizierung
            password: Passwort für SQL-Authentifizierung
        """
        self.server = server
        self.database = database
        self.trusted_connection = trusted_connection
        self.username = username
        self.password = password
        
        # Die Funktion get_connection_string erwartet keine Parameter für Server und Datenbank
        connection_string = get_connection_string(
            trusted_connection=trusted_connection,
            username=username,
            password=password
        )
        
        try:
            self.engine = create_engine(
                connection_string,
                echo=False,  # SQL-Debug-Ausgabe deaktivieren
                future=True  # SQLAlchemy 2.0-Verhalten aktivieren
            )
            
            # Ausführliches Login-Logging
            log_database_connection(
                server=server,
                database=database,
                trusted_connection=trusted_connection,
                username=username
            )
            
            # Zusätzliches Standard-Logging
            logger.info(f"Datenbankverbindung hergestellt: Server={server}, Database={database}")
        except Exception as e:
            error_msg = f"Fehler beim Herstellen der Datenbankverbindung: {str(e)}"
            log_database_error(error=e, operation="Verbindungsaufbau")
            logger.error(error_msg)
            raise
    
    def change_database(self, database_name: str) -> Dict[str, Any]:
        """Wechselt die aktive Datenbank
        
        Args:
            database_name: Name der Datenbank
            
        Returns:
            Dictionary mit Erfolg oder Fehler
        """
        try:
            # Führe USE-Befehl aus, um die Datenbank zu wechseln
            with self.engine.connect() as conn:
                conn.execute(text(f"USE {database_name}"))
                conn.commit()
                
                # Aktualisiere die interne Datenbankreferenz
                self.database = database_name
                
                logger.info(f"Datenbank gewechselt zu: {database_name}")
                return {
                    "success": True,
                    "message": f"Datenbank gewechselt zu {database_name}"
                }
                
        except SQLAlchemyError as e:
            error_msg = f"Fehler beim Wechseln der Datenbank zu {database_name}: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg
            }
        except Exception as e:
            error_msg = f"Unerwarteter Fehler beim Wechseln der Datenbank: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg
            }
    
    def test_connection(self) -> Dict[str, Any]:
        """Testet die Datenbankverbindung"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT @@VERSION as version, DB_NAME() as db_name"))
                row = result.fetchone()
                return {
                    "status": "connected",
                    "version": row.version if row else "Unknown",
                    "database": row.db_name if row else "Unknown"
                }
        except Exception as e:
            logger.error(f"Verbindungstest fehlgeschlagen: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None, database: Optional[str] = None) -> Dict[str, Any]:
        """
        Führt eine SQL-Abfrage aus
        
        Args:
            query (str): SQL-Abfrage
            params (dict, optional): Parameter für die Abfrage
            database (str, optional): Name der Datenbank für diese Abfrage
            
        Returns:
            dict: Ergebnis der Abfrage
        """
        try:
            with self.engine.connect() as conn:
                # Wenn eine Datenbank angegeben ist, wechsle zu dieser Datenbank für diese Abfrage
                if database:
                    logger.info(f"Temporärer Datenbankwechsel für Abfrage: {database}")
                    conn.execute(text(f"USE {database}"))
                    conn.commit()
                
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                
                # Prüfen ob es ein SELECT-Statement ist
                if query.strip().upper().startswith('SELECT'):
                    rows = []
                    columns = list(result.keys()) if result.keys() else []
                    
                    for row in result:
                        row_dict = {}
                        for i, col in enumerate(columns):
                            value = row[i]
                            # Behandlung verschiedener Datentypen
                            if hasattr(value, 'isoformat'):  # datetime
                                row_dict[col] = value.isoformat()
                            elif isinstance(value, (bytes, bytearray)):  # binary data
                                row_dict[col] = value.hex()
                            else:
                                row_dict[col] = value
                        rows.append(row_dict)
                    
                    return {
                        "success": True,
                        "rowCount": len(rows),
                        "columns": columns,
                        "rows": rows
                    }
                else:
                    # Für INSERT, UPDATE, DELETE, etc.
                    conn.commit()
                    return {
                        "success": True,
                        "rowsAffected": result.rowcount
                    }
                    
        except SQLAlchemyError as e:
            logger.error(f"SQL-Fehler: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"Unerwarteter Fehler: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_databases(self) -> List[Dict[str, Any]]:
        """Listet alle Datenbanken auf"""
        query = """
        SELECT 
            name,
            database_id,
            create_date,
            compatibility_level,
            state_desc
        FROM sys.databases
        WHERE database_id > 4  -- Systemdatenbanken ausschließen
        ORDER BY name
        """
        result = self.execute_query(query)
        return result.get("rows", []) if result.get("success") else []
    
    def list_tables(self, database: Optional[str] = None) -> List[Dict[str, Any]]:
        """Listet alle Tabellen auf"""
        query = """
        SELECT 
            TABLE_SCHEMA,
            TABLE_NAME,
            TABLE_TYPE
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_SCHEMA, TABLE_NAME
        """
        result = self.execute_query(query)
        return result.get("rows", []) if result.get("success") else []
    
    def describe_table(self, table_name: str) -> Dict[str, Any]:
        """Beschreibt eine Tabelle"""
        try:
            # Spalteninformationen
            columns_query = """
            SELECT 
                COLUMN_NAME as name,
                DATA_TYPE as type,
                IS_NULLABLE as nullable,
                COLUMN_DEFAULT as default_value,
                CHARACTER_MAXIMUM_LENGTH as max_length
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = :table_name
            ORDER BY ORDINAL_POSITION
            """
            
            # Primärschlüssel
            pk_query = """
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
            WHERE TABLE_NAME = :table_name
            AND CONSTRAINT_NAME LIKE 'PK_%'
            """
            
            # Fremdschlüssel
            fk_query = """
            SELECT 
                ccu.COLUMN_NAME as COLUMN_NAME,
                kcu.TABLE_NAME as REFERENCED_TABLE_NAME,
                kcu.COLUMN_NAME as REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.CONSTRAINT_COLUMN_USAGE ccu
            JOIN INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc 
                ON ccu.CONSTRAINT_NAME = rc.CONSTRAINT_NAME
            JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu 
                ON kcu.CONSTRAINT_NAME = rc.UNIQUE_CONSTRAINT_NAME
            WHERE ccu.TABLE_NAME = :table_name
            """
            
            columns_result = self.execute_query(columns_query, {"table_name": table_name})
            pk_result = self.execute_query(pk_query, {"table_name": table_name})
            fk_result = self.execute_query(fk_query, {"table_name": table_name})
            
            return {
                "tableName": table_name,
                "columns": columns_result.get("rows", []) if columns_result.get("success") else [],
                "primaryKeys": [row["COLUMN_NAME"] for row in pk_result.get("rows", [])] if pk_result.get("success") else [],
                "foreignKeys": fk_result.get("rows", []) if fk_result.get("success") else [],
                "indexes": []  # Kann später erweitert werden
            }
            
        except Exception as e:
            logger.error(f"Fehler beim Beschreiben der Tabelle {table_name}: {str(e)}")
            return {"error": str(e)}

# Globale Instanz mit Konfigurationswerten
from config import SERVER_NAME, DATABASE_NAME, SQL_TRUSTED_CONNECTION, SQL_USERNAME, SQL_PASSWORD

# Globale Instanz
db_service = DatabaseService(
    server=SERVER_NAME,
    database=DATABASE_NAME,
    trusted_connection=SQL_TRUSTED_CONNECTION,
    username=SQL_USERNAME,
    password=SQL_PASSWORD
)

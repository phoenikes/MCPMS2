"""
Datenbankservice für SQL Server-Operationen mit SQLAlchemy 2.0
"""
import logging
import os
import time
from typing import Dict, List, Any, Optional, Tuple, Union
from sqlalchemy import create_engine, text, MetaData, Table, inspect
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from config import get_connection_string
import sys

# Füge den Projektpfad zum Systempfad hinzu, um den Import zu ermöglichen
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from logging_config import log_database_connection, log_database_error, log_sql_query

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
        
        # Die Funktion get_connection_string mit allen Parametern aufrufen
        connection_string = get_connection_string(
            trusted_connection=trusted_connection,
            username=username,
            password=password,
            server=server,
            database=database
        )
        
        # Verbindungsparameter extrahieren (ohne sensible Daten)
        connection_params = {
            'server': server,
            'database': database,
            'trusted_connection': trusted_connection,
            'driver': 'ODBC Driver 17 for SQL Server'  # Standard-Treiber
        }
        
        if not trusted_connection and username:
            connection_params['username'] = username
            # Passwort wird absichtlich nicht hinzugefügt
        
        try:
            self.engine = create_engine(
                connection_string,
                echo=False,  # SQL-Debug-Ausgabe deaktivieren
                future=True  # SQLAlchemy 2.0-Verhalten aktivieren
            )
            
            # Port aus der Verbindungszeichenfolge extrahieren oder Standardwert verwenden
            port = 1433  # SQL Server-Standardport
            if ',' in server:
                # Format: server,port
                server_parts = server.split(',')
                if len(server_parts) > 1:
                    try:
                        port = int(server_parts[1])
                    except ValueError:
                        pass
            
            # Ausführliches Login-Logging mit erweiterten Informationen
            log_database_connection(
                server=server,
                database=database,
                trusted_connection=trusted_connection,
                username=username,
                port=port,
                connection_params=connection_params
            )
            
            # Zusätzliches Standard-Logging
            logger.info(f"Datenbankverbindung hergestellt: Server={server}, Database={database}")
        except Exception as e:
            error_msg = f"Fehler beim Herstellen der Datenbankverbindung: {str(e)}"
            log_database_error(
                error=e, 
                operation="Verbindungsaufbau",
                context=connection_params
            )
            logger.error(error_msg)
            raise
    
    def change_database(self, database_name: str) -> Dict[str, Any]:
        """Wechselt die aktive Datenbank
        
        Args:
            database_name: Name der Datenbank
            
        Returns:
            Dictionary mit Erfolg oder Fehler
        """
        start_time = time.time()
        old_database = self.database
        
        try:
            # Führe USE-Befehl aus, um die Datenbank zu wechseln
            with self.engine.connect() as conn:
                conn.execute(text(f"USE {database_name}"))
                conn.commit()
                
                # Aktualisiere die interne Datenbankreferenz
                self.database = database_name
                
                # Protokolliere den Datenbankwechsel mit erweiterten Informationen
                log_sql_query(
                    query=f"USE {database_name}",
                    database=old_database,
                    duration_ms=(time.time() - start_time) * 1000
                )
                
                logger.info(f"Datenbank gewechselt zu: {database_name}")
                return {
                    "success": True,
                    "message": f"Datenbank gewechselt zu {database_name}"
                }
                
        except SQLAlchemyError as e:
            error_msg = f"Fehler beim Wechseln der Datenbank zu {database_name}: {str(e)}"
            
            # Erweiterte Fehlerprotokollierung
            log_database_error(
                error=e,
                operation="Datenbankwechsel",
                query=f"USE {database_name}",
                database=old_database
            )
            
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg
            }
        except Exception as e:
            error_msg = f"Unerwarteter Fehler beim Wechseln der Datenbank: {str(e)}"
            
            # Erweiterte Fehlerprotokollierung
            log_database_error(
                error=e,
                operation="Datenbankwechsel (Unerwarteter Fehler)",
                query=f"USE {database_name}",
                database=old_database
            )
            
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
            
    def backup_database(self, database_name: str, backup_path: str, backup_filename: str) -> Dict[str, Any]:
        """Erstellt ein Backup einer Datenbank
        
        Args:
            database_name: Name der zu sichernden Datenbank
            backup_path: Pfad, an dem das Backup gespeichert werden soll (z.B. 'C:\\Temp')
            backup_filename: Name der Backup-Datei (z.B. 'test.bak')
            
        Returns:
            Dictionary mit Erfolg oder Fehler
        """
        start_time = time.time()
        
        # Sicherstellen, dass der Backup-Dateiname mit .bak endet
        if not backup_filename.lower().endswith('.bak'):
            backup_filename += '.bak'
        
        # Sicherstellen, dass der Pfad mit Backslash endet
        if not backup_path.endswith('\\'):
            backup_path += '\\'
        
        full_backup_path = backup_path + backup_filename
        
        try:
            # Direkte Verwendung von pyodbc mit autocommit=True
            # Wir umgehen SQLAlchemy komplett für diese Operation
            import pyodbc
            
            # Verbindungsparameter aus den Klassenattributen extrahieren
            server = self.server
            trusted_connection = self.trusted_connection
            username = self.username if not trusted_connection else None
            password = self.password if not trusted_connection else None
            driver = 'ODBC Driver 17 for SQL Server'
            
            # Verbindungsstring erstellen
            if trusted_connection:
                conn_str = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database_name};Trusted_Connection=yes;"
            else:
                conn_str = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database_name};UID={username};PWD={password};"
            
            # Verbindung mit autocommit=True herstellen
            logger.info(f"Stelle direkte pyodbc-Verbindung mit autocommit=True her")
            conn = pyodbc.connect(conn_str, autocommit=True)
            
            # Versuche zuerst das Backup mit dem angegebenen Pfad
            try:
                # SQL-Befehl für das Backup erstellen
                backup_query = f"""
                BACKUP DATABASE [{database_name}] 
                TO DISK = N'{full_backup_path}' 
                WITH NOFORMAT, NOINIT, NAME = N'{database_name}-Full Database Backup', 
                SKIP, NOREWIND, NOUNLOAD, STATS = 10
                """
                
                logger.info(f"Starte Backup der Datenbank '{database_name}' nach '{full_backup_path}'")
                
                cursor = conn.cursor()
                logger.info(f"Führe Backup-Befehl aus: {backup_query}")
                cursor.execute(backup_query)
                cursor.close()
                logger.info(f"Backup-Befehl erfolgreich ausgeführt")
                
                # Wenn wir hierher kommen, war das Backup erfolgreich
                used_path = full_backup_path
            except pyodbc.Error as e:
                # Wenn der Pfad nicht zugänglich ist, versuche es mit dem Standardpfad
                if "Betriebssystemfehler 3" in str(e) or "Das System kann den angegebenen Pfad nicht finden" in str(e):
                    logger.warning(f"Pfad '{full_backup_path}' ist für SQL Server nicht zugänglich. Versuche Standardpfad...")
                    
                    # Versuche, den Namen der Backup-Datei zu verwenden, aber im Standardpfad
                    default_backup_query = f"""
                    BACKUP DATABASE [{database_name}] 
                    TO DISK = N'{backup_filename}' 
                    WITH NOFORMAT, NOINIT, NAME = N'{database_name}-Full Database Backup', 
                    SKIP, NOREWIND, NOUNLOAD, STATS = 10
                    """
                    
                    logger.info(f"Starte Backup der Datenbank '{database_name}' mit Standardpfad und Dateiname '{backup_filename}'")
                    
                    cursor = conn.cursor()
                    logger.info(f"Führe Backup-Befehl aus: {default_backup_query}")
                    cursor.execute(default_backup_query)
                    cursor.close()
                    logger.info(f"Backup-Befehl mit Standardpfad erfolgreich ausgeführt")
                    
                    # Wenn wir hierher kommen, war das Backup mit dem Standardpfad erfolgreich
                    used_path = f"<SQL Server Standardpfad>/{backup_filename}"
                else:
                    # Andere Fehler weiterleiten
                    raise
            finally:
                conn.close()
            
            duration_ms = (time.time() - start_time) * 1000
            
            # Protokolliere das Backup mit erweiterten Informationen
            log_sql_query(
                query=f"BACKUP DATABASE [{database_name}]",
                database=database_name,
                duration_ms=duration_ms
            )
            
            # Zusätzliches Logging für das Backup
            logger.info(f"Backup der Datenbank '{database_name}' nach '{used_path}' erfolgreich abgeschlossen in {duration_ms:.2f} ms")
            
            return {
                "success": True,
                "database": database_name,
                "backup_path": used_path,
                "duration_ms": duration_ms,
                "message": f"Backup der Datenbank '{database_name}' erfolgreich erstellt"
            }
                
        except SQLAlchemyError as e:
            error_msg = f"Fehler beim Erstellen des Backups für Datenbank '{database_name}': {str(e)}"
            
            # Erweiterte Fehlerprotokollierung
            log_database_error(
                error=e,
                operation="Datenbank-Backup",
                query=f"BACKUP DATABASE [{database_name}]",
                database=database_name
            )
            
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "database": database_name
            }
        except Exception as e:
            error_msg = f"Unerwarteter Fehler beim Erstellen des Backups: {str(e)}"
            
            # Erweiterte Fehlerprotokollierung
            log_database_error(
                error=e,
                operation="Datenbank-Backup (Unerwarteter Fehler)",
                query=f"BACKUP DATABASE [{database_name}]",
                database=database_name
            )
            
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "database": database_name
            }
    
    def execute_query(self, query: str, params: Optional[Union[List[Any], Dict[str, Any]]] = None, database: Optional[str] = None) -> Dict[str, Any]:
        """
        Führt eine SQL-Abfrage aus mit erweitertem Logging
        
        Args:
            query (str): SQL-Abfrage
            params (dict, optional): Parameter für die Abfrage
            database (str, optional): Name der Datenbank für diese Abfrage
            
        Returns:
            dict: Ergebnis der Abfrage
        """
        start_time = time.time()  # Startzeit für Performance-Messung
        active_db = database or self.database  # Aktive Datenbank für Logging
        rows_affected = 0
        result_size = 0
        
        try:
            with self.engine.connect() as conn:
                # Wenn eine Datenbank angegeben ist, wechsle zu dieser Datenbank für diese Abfrage
                if database:
                    logger.info(f"Temporärer Datenbankwechsel für Abfrage: {database}")
                    conn.execute(text(f"USE {database}"))
                    conn.commit()
                
                # Abfrage ausführen und Zeit messen
                query_start = time.time()
                if params:
                    # Unterstützung für sowohl Listen als auch Dictionaries
                    if isinstance(params, list):
                        logger.info(f"Führe Abfrage mit Listen-Parametern aus: {params}")
                        # SQLAlchemy 2.0 erwartet für Listen-Parameter ein Dictionary oder eine Liste von Tupeln
                        # Konvertiere die einfache Liste in ein Dictionary mit nummerierten Parametern
                        param_dict = {}
                        # Ersetze Fragezeichen im SQL durch benannte Parameter
                        modified_query = query
                        for i, param in enumerate(params):
                            param_name = f"param_{i}"
                            param_dict[param_name] = param
                            # Ersetze nur das erste Fragezeichen
                            modified_query = modified_query.replace('?', f":{param_name}", 1)
                        
                        logger.info(f"Konvertierte Abfrage: {modified_query} mit Parametern: {param_dict}")
                        result = conn.execute(text(modified_query), param_dict)
                    else:
                        logger.info(f"Führe Abfrage mit Dictionary-Parametern aus: {params}")
                        result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                query_duration = time.time() - query_start
                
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
                    
                    result_size = len(rows)
                    
                    # Protokolliere die SQL-Abfrage mit Performance-Metriken
                    log_sql_query(
                        query=query,
                        database=active_db,
                        duration_ms=query_duration * 1000,  # Umrechnung in Millisekunden
                        result_size=result_size
                    )
                    
                    return {
                        "success": True,
                        "rowCount": result_size,
                        "columns": columns,
                        "rows": rows
                    }
                else:
                    # Für INSERT, UPDATE, DELETE, etc.
                    conn.commit()
                    rows_affected = result.rowcount
                    
                    # Protokolliere die SQL-Abfrage mit Performance-Metriken
                    log_sql_query(
                        query=query,
                        database=active_db,
                        duration_ms=query_duration * 1000,  # Umrechnung in Millisekunden
                        rows_affected=rows_affected
                    )
                    
                    return {
                        "success": True,
                        "rowsAffected": rows_affected
                    }
                    
        except SQLAlchemyError as e:
            # Berechne die Gesamtdauer bis zum Fehler
            error_duration = time.time() - start_time
            
            # Erweiterte Fehlerprotokollierung
            log_database_error(
                error=e,
                operation="SQL-Ausführung",
                query=query,
                database=active_db,
                context={
                    "params": str(params) if params else "Keine",
                    "duration_ms": error_duration * 1000
                }
            )
            
            logger.error(f"SQL-Fehler: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
        except Exception as e:
            # Berechne die Gesamtdauer bis zum Fehler
            error_duration = time.time() - start_time
            
            # Erweiterte Fehlerprotokollierung
            log_database_error(
                error=e,
                operation="SQL-Ausführung (Unerwarteter Fehler)",
                query=query,
                database=active_db,
                context={
                    "params": str(params) if params else "Keine",
                    "duration_ms": error_duration * 1000
                }
            )
            
            logger.error(f"Unerwarteter Fehler: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
        finally:
            # Gesamtdauer der Operation berechnen
            total_duration = time.time() - start_time
            if total_duration > 1.0:  # Mehr als 1 Sekunde
                logger.warning(f"Langsame Abfrage: {total_duration:.2f}s, DB: {active_db}")
    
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
    
    def create_session(self) -> Session:
        """
        Erstellt eine neue SQLAlchemy-Session für Datenbankoperationen.
        
        Returns:
            Session: Eine neue SQLAlchemy-Session
        """
        try:
            # Session-Factory erstellen
            Session = sessionmaker(bind=self.engine)
            
            # Neue Session erstellen
            session = Session()
            
            logger.debug(f"Neue Datenbanksession erstellt für {self.server}/{self.database}")
            return session
        except Exception as e:
            logger.error(f"Fehler beim Erstellen der Datenbanksession: {str(e)}")
            raise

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

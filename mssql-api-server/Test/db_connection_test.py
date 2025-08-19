"""
Datenbankverbindungstest

Dieses Skript testet die Verbindung zur Datenbank und protokolliert ausführliche Informationen.
"""
import os
import sys
import logging
from datetime import datetime

# Projektpfad zum Systempfad hinzufügen
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SERVER_NAME, DATABASE_NAME, SQL_TRUSTED_CONNECTION, SQL_USERNAME, SQL_PASSWORD
from services.database_service import DatabaseService
from logging_config import setup_logging, log_database_connection

def main():
    """Hauptfunktion"""
    # Logging-System initialisieren
    loggers = setup_logging()
    logger = logging.getLogger('database')
    
    print(f"Datenbankverbindungstest gestartet um {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Server: {SERVER_NAME}")
    print(f"Datenbank: {DATABASE_NAME}")
    print(f"Authentifizierung: {'Windows' if SQL_TRUSTED_CONNECTION else 'SQL Server'}")
    
    try:
        # Datenbankverbindung herstellen
        db_service = DatabaseService(
            server=SERVER_NAME,
            database=DATABASE_NAME,
            trusted_connection=SQL_TRUSTED_CONNECTION,
            username=SQL_USERNAME,
            password=SQL_PASSWORD
        )
        
        # Verbindung testen
        result = db_service.test_connection()
        
        if result.get("status") == "connected":
            print("\nVerbindung erfolgreich hergestellt!")
            print(f"SQL Server Version: {result.get('version')}")
            print(f"Aktuelle Datenbank: {result.get('database')}")
            
            # Datenbanken auflisten
            print("\nVerfügbare Datenbanken:")
            databases = db_service.list_databases()
            for i, db in enumerate(databases, 1):
                print(f"{i}. {db.get('name', 'Unbekannt')}")
            
            # Tabellen auflisten
            print("\nTabellen in der aktuellen Datenbank:")
            tables = db_service.list_tables()
            for i, table in enumerate(tables, 1):
                schema = table.get('TABLE_SCHEMA', 'Unbekannt')
                name = table.get('TABLE_NAME', 'Unbekannt')
                table_type = table.get('TABLE_TYPE', 'Unbekannt')
                print(f"{i}. {schema}.{name} ({table_type})")
                
                # Begrenze die Ausgabe auf 20 Tabellen, um die Übersichtlichkeit zu wahren
                if i >= 20:
                    remaining = len(tables) - 20
                    print(f"... und {remaining} weitere Tabellen")
                    break
                
            print("\nLog-Dateien wurden im Verzeichnis 'logging' gespeichert.")
        else:
            print("\nFehler bei der Verbindung zur Datenbank:")
            print(result.get("error", "Unbekannter Fehler"))
    
    except Exception as e:
        print(f"\nFehler: {str(e)}")
        logger.error(f"Fehler im Verbindungstest: {str(e)}")

if __name__ == "__main__":
    main()

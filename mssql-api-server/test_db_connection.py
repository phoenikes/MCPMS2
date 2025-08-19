"""
Einfaches Skript zum Testen der Datenbankverbindung und Abfrage von Untersuchungen
"""
from services.database_service import DatabaseService
import logging

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """Hauptfunktion zum Testen der Datenbankverbindung und Abfrage"""
    try:
        # Datenbankservice initialisieren
        logger.info("Initialisiere Datenbankverbindung...")
        db = DatabaseService(
            server='SQL-KI\\SQL_KI',
            database='SuPDatabase',
            trusted_connection=True
        )
        
        # Verbindung testen
        logger.info("Teste Verbindung zur Standarddatenbank...")
        connection_result = db.test_connection()
        logger.info(f"Verbindungsergebnis: {connection_result}")
        
        # Zur SQLHK-Datenbank wechseln
        logger.info("Wechsle zur SQLHK-Datenbank...")
        change_result = db.change_database('SQLHK')
        logger.info(f"Datenbankwechsel-Ergebnis: {change_result}")
        
        if change_result.get('success'):
            # Verbindung zur neuen Datenbank testen
            logger.info("Teste Verbindung zur SQLHK-Datenbank...")
            connection_result = db.test_connection()
            logger.info(f"Verbindungsergebnis: {connection_result}")
            
            # Prüfen, ob die Tabelle Untersuchung existiert
            logger.info("Prüfe, ob die Tabelle 'Untersuchung' existiert...")
            table_exists_query = "SELECT CASE WHEN EXISTS (SELECT 1 FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'Untersuchung') THEN 1 ELSE 0 END AS TableExists"
            table_exists_result = db.execute_query(table_exists_query, [])
            if table_exists_result.get('success') and table_exists_result.get('data'):
                table_exists = table_exists_result['data'][0]['TableExists'] == 1
                logger.info(f"Tabelle 'Untersuchung' existiert: {table_exists}")
                
                if table_exists:
                    # Anzahl der Untersuchungen für den 31.07.2025 abfragen
                    logger.info("Abfrage der Untersuchungen für den 31.07.2025...")
                    query = "SELECT COUNT(*) AS Anzahl FROM Untersuchung WHERE Datum = '31.07.2025'"
                    result = db.execute_query(query, [])
                    logger.info(f"Abfrageergebnis: {result}")
                    
                    if result.get('success') and result.get('data'):
                        anzahl = result['data'][0]['Anzahl']
                        logger.info(f"Anzahl der Untersuchungen für den 31.07.2025: {anzahl}")
                        
                        if anzahl > 0:
                            # Details der Untersuchungen abfragen
                            logger.info("Abfrage der Details der Untersuchungen...")
                            details_query = "SELECT TOP 5 * FROM Untersuchung WHERE Datum = '31.07.2025'"
                            details_result = db.execute_query(details_query, [])
                            logger.info(f"Details-Abfrageergebnis: {details_result}")
                    else:
                        logger.error(f"Fehler bei der Abfrage: {result.get('error')}")
            else:
                logger.error(f"Fehler beim Prüfen der Tabelle: {table_exists_result.get('error')}")
        else:
            logger.error(f"Fehler beim Datenbankwechsel: {change_result.get('error')}")
            
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()

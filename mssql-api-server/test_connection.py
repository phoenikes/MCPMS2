import pyodbc
import logging

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_sql_connection():
    """Testet die Verbindung zum SQL Server"""
    try:
        conn_str = 'DRIVER={ODBC Driver 17 for SQL Server};SERVER=SQL-KI\\SQL_KI;DATABASE=SuPDatabase;Trusted_Connection=yes;TrustServerCertificate=yes'
        logger.info(f"Versuche Verbindung mit: {conn_str}")
        
        conn = pyodbc.connect(conn_str)
        logger.info("Verbindung erfolgreich hergestellt!")
        
        # Teste eine einfache Abfrage
        cursor = conn.cursor()
        cursor.execute("SELECT @@VERSION")
        row = cursor.fetchone()
        logger.info(f"SQL Server Version: {row[0]}")
        
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Fehler bei der Verbindung: {str(e)}")
        return False

if __name__ == "__main__":
    test_sql_connection()

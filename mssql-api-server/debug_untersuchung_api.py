"""
Debug-Skript für die Untersuchungs-API.
Dieses Skript führt eine detaillierte Analyse der Untersuchungs-API durch und vergleicht die Ergebnisse
mit einer direkten Datenbankabfrage.
"""
import logging
import pyodbc
import requests
import json
from datetime import datetime
from decimal import Decimal
import traceback
import sys

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class DecimalEncoder(json.JSONEncoder):
    """JSON-Encoder für Decimal-Objekte"""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def get_connection():
    """Stellt eine direkte Verbindung zur SQLHK-Datenbank her"""
    conn_str = (
        "Driver={ODBC Driver 17 for SQL Server};"
        "Server=SQL-KI\\SQL_KI;"
        "Database=SQLHK;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

def get_untersuchungen_direkt(datum=None):
    """Holt Untersuchungen direkt aus der Datenbank mit optionalem Datumsfilter"""
    conn = get_connection()
    cursor = conn.cursor()
    
    sql = "SELECT * FROM Untersuchung"
    params = []
    
    if datum:
        sql += " WHERE Datum = ?"
        params.append(datum)
    
    logger.info(f"Direkte DB-Abfrage: {sql} mit Parametern: {params}")
    cursor.execute(sql, params)
    
    # Spaltennamen abrufen
    columns = [column[0] for column in cursor.description]
    
    # Ergebnisse als Liste von Dictionaries zurückgeben
    results = []
    for row in cursor.fetchall():
        # Konvertiere Datum-Objekte in Strings
        row_dict = {}
        for i, value in enumerate(row):
            if isinstance(value, datetime):
                row_dict[columns[i]] = value.strftime('%d.%m.%Y')
            elif isinstance(value, Decimal):
                row_dict[columns[i]] = float(value)
            else:
                row_dict[columns[i]] = value
        results.append(row_dict)
    
    cursor.close()
    conn.close()
    
    return {
        "success": True,
        "count": len(results),
        "data": results
    }

def get_untersuchungen_api(datum=None):
    """Holt Untersuchungen über die API mit optionalem Datumsfilter"""
    url = "http://localhost:7007/api/untersuchung"
    
    params = {}
    if datum:
        params["datum"] = datum
    
    logger.info(f"API-Abfrage: {url} mit Parametern: {params}")
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        return response.json()
    else:
        logger.error(f"API-Fehler: {response.status_code} - {response.text}")
        return {
            "success": False,
            "error": f"API-Fehler: {response.status_code}",
            "count": 0,
            "data": []
        }

def debug_untersuchung_service():
    """
    Führt eine detaillierte Analyse des UntersuchungService durch,
    indem es direkt die Methoden des Services aufruft.
    """
    try:
        # Importiere die benötigten Module
        from services.database_service import DatabaseService
        from services.untersuchung_service import UntersuchungService
        
        # Initialisiere die Services
        db_service = DatabaseService(server="SQL-KI\\SQL_KI", database="SuPDatabase")
        untersuchung_service = UntersuchungService(db_service)
        
        # Teste den Datenbankwechsel
        logger.info("Teste Datenbankwechsel zu SQLHK...")
        result = db_service.change_database("SQLHK")
        logger.info(f"Datenbankwechsel-Ergebnis: {result}")
        
        # Überprüfe die aktuelle Datenbank
        check_db = db_service.execute_query("SELECT DB_NAME() AS CurrentDB", [])
        if check_db and 'rows' in check_db and len(check_db['rows']) > 0:
            current_db = check_db['rows'][0][0]
            logger.info(f"Aktuelle Datenbank nach Wechsel: {current_db}")
        
        # Überprüfe die Tabelle Untersuchung
        logger.info("Überprüfe Tabelle Untersuchung...")
        check_table = db_service.execute_query(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = ?", 
            ["Untersuchung"]
        )
        if check_table and 'rows' in check_table and len(check_table['rows']) > 0:
            table_exists = check_table['rows'][0][0] > 0
            logger.info(f"Tabelle Untersuchung existiert: {table_exists}")
        
        # Überprüfe die Spalten der Tabelle Untersuchung
        logger.info("Überprüfe Spalten der Tabelle Untersuchung...")
        check_columns = db_service.execute_query(
            "SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = ?",
            ["Untersuchung"]
        )
        if check_columns and 'rows' in check_columns:
            logger.info("Spalten der Tabelle Untersuchung:")
            for row in check_columns['rows']:
                logger.info(f"  - {row[0]} ({row[1]})")
        
        # Teste die find_untersuchung-Methode mit Datum-Filter
        test_datum = "31.07.2025"
        logger.info(f"Teste find_untersuchung mit Datum={test_datum}...")
        filters = {"Datum": test_datum}
        result = untersuchung_service.find_untersuchung(filters)
        
        logger.info(f"find_untersuchung Ergebnis-Typ: {type(result)}")
        logger.info(f"find_untersuchung Ergebnis-Länge: {len(result) if result else 'None'}")
        
        # Speichere das Ergebnis für weitere Analyse
        with open("debug_untersuchung_service_result.json", "w", encoding="utf-8") as f:
            json.dump(result, f, cls=DecimalEncoder, ensure_ascii=False, indent=2)
        
        logger.info("Debug-Ergebnis in debug_untersuchung_service_result.json gespeichert.")
        
        return result
    except Exception as e:
        logger.error(f"Fehler beim Debuggen des UntersuchungService: {str(e)}")
        logger.error(traceback.format_exc())
        return None

def debug_database_service_execute_query():
    """
    Führt eine detaillierte Analyse der execute_query-Methode des DatabaseService durch.
    """
    try:
        from services.database_service import DatabaseService
        
        # Initialisiere den DatabaseService
        db_service = DatabaseService(server="SQL-KI\\SQL_KI", database="SuPDatabase")
        
        # Wechsle zur SQLHK-Datenbank
        logger.info("Wechsle zur SQLHK-Datenbank...")
        result = db_service.change_database("SQLHK")
        logger.info(f"Datenbankwechsel-Ergebnis: {result}")
        
        # Teste die execute_query-Methode mit verschiedenen Parametertypen
        test_datum = "31.07.2025"
        
        # Test 1: Mit Liste als Parameter
        logger.info("Test 1: execute_query mit Liste als Parameter...")
        sql = "SELECT * FROM Untersuchung WHERE Datum = ?"
        params_list = [test_datum]
        result_list = db_service.execute_query(sql, params_list)
        
        logger.info(f"Ergebnis mit Listen-Parametern: {result_list.get('rowCount', 0)} Zeilen")
        
        # Test 2: Mit Dictionary als Parameter
        logger.info("Test 2: execute_query mit Dictionary als Parameter...")
        sql = "SELECT * FROM Untersuchung WHERE Datum = :datum"
        params_dict = {"datum": test_datum}
        result_dict = db_service.execute_query(sql, params_dict)
        
        logger.info(f"Ergebnis mit Dictionary-Parametern: {result_dict.get('rowCount', 0)} Zeilen")
        
        # Speichere die Ergebnisse für weitere Analyse
        with open("debug_execute_query_list_result.json", "w", encoding="utf-8") as f:
            json.dump(result_list, f, cls=DecimalEncoder, ensure_ascii=False, indent=2)
        
        with open("debug_execute_query_dict_result.json", "w", encoding="utf-8") as f:
            json.dump(result_dict, f, cls=DecimalEncoder, ensure_ascii=False, indent=2)
        
        logger.info("Debug-Ergebnisse in JSON-Dateien gespeichert.")
        
        return {
            "list_result": result_list,
            "dict_result": result_dict
        }
    except Exception as e:
        logger.error(f"Fehler beim Debuggen des DatabaseService: {str(e)}")
        logger.error(traceback.format_exc())
        return None

def main():
    """Hauptfunktion für den Vergleich"""
    test_datum = "31.07.2025"
    
    logger.info(f"=== Debug der Untersuchungs-API mit Datum: {test_datum} ===\n")
    
    # 1. Direkte Datenbankabfrage
    logger.info("1. Führe direkte Datenbankabfrage aus...")
    direkt_ergebnis = get_untersuchungen_direkt(test_datum)
    logger.info(f"Direkte DB-Abfrage Ergebnis: {direkt_ergebnis['count']} Untersuchungen gefunden")
    
    # 2. API-Abfrage
    logger.info("\n2. Führe API-Abfrage aus...")
    api_ergebnis = get_untersuchungen_api(test_datum)
    logger.info(f"API-Abfrage Ergebnis: {api_ergebnis['count']} Untersuchungen gefunden")
    
    # 3. Debug des UntersuchungService
    logger.info("\n3. Führe Debug des UntersuchungService aus...")
    service_ergebnis = debug_untersuchung_service()
    
    # 4. Debug des DatabaseService execute_query
    logger.info("\n4. Führe Debug des DatabaseService execute_query aus...")
    execute_query_ergebnis = debug_database_service_execute_query()
    
    # Speichere alle Ergebnisse für detaillierte Analyse
    with open("debug_direkte_abfrage_ergebnis.json", "w", encoding="utf-8") as f:
        json.dump(direkt_ergebnis, f, cls=DecimalEncoder, ensure_ascii=False, indent=2)
    
    with open("debug_api_abfrage_ergebnis.json", "w", encoding="utf-8") as f:
        json.dump(api_ergebnis, f, cls=DecimalEncoder, ensure_ascii=False, indent=2)
    
    logger.info("\nDebug-Ergebnisse wurden in JSON-Dateien gespeichert.")

if __name__ == "__main__":
    main()

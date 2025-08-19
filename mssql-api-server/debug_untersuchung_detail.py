"""
Detailliertes Debug-Skript für die Untersuchungs-API.
Dieses Skript führt eine tiefgehende Analyse der Untersuchungs-API durch und verfolgt
den gesamten Ablauf von der API-Anfrage bis zur SQL-Ausführung.
"""
import logging
import pyodbc
import json
import sys
import traceback
from datetime import datetime
from decimal import Decimal

# Konfiguriere Logging
logging.basicConfig(
    level=logging.DEBUG,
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

def direkter_db_test():
    """Führt eine direkte Datenbankabfrage durch, um zu überprüfen, ob Daten vorhanden sind"""
    try:
        conn_str = (
            "Driver={ODBC Driver 17 for SQL Server};"
            "Server=SQL-KI\\SQL_KI;"
            "Database=SQLHK;"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
        
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        # Überprüfe die aktuelle Datenbank
        cursor.execute("SELECT DB_NAME() AS CurrentDB")
        current_db = cursor.fetchone()[0]
        logger.info(f"Aktuelle Datenbank: {current_db}")
        
        # Überprüfe die Tabelle Untersuchung
        cursor.execute("SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'Untersuchung'")
        table_exists = cursor.fetchone()[0] > 0
        logger.info(f"Tabelle Untersuchung existiert: {table_exists}")
        
        # Überprüfe die Spalten der Tabelle Untersuchung
        cursor.execute("SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'Untersuchung'")
        columns = cursor.fetchall()
        logger.info("Spalten der Tabelle Untersuchung:")
        for column in columns:
            logger.info(f"  - {column[0]} ({column[1]})")
        
        # Teste die Abfrage mit Datum-Filter
        test_datum = "31.07.2025"
        logger.info(f"Teste Abfrage mit Datum={test_datum}...")
        
        # Überprüfe, ob die Spalte Datum existiert
        datum_spalte = next((col for col in columns if col[0].upper() == 'DATUM'), None)
        if datum_spalte:
            logger.info(f"Spalte Datum gefunden: {datum_spalte[0]} ({datum_spalte[1]})")
        else:
            logger.error("Spalte Datum nicht gefunden!")
        
        # Führe die Abfrage mit Fragezeichen-Parameter aus
        cursor.execute("SELECT * FROM Untersuchung WHERE Datum = ?", test_datum)
        rows_question_mark = cursor.fetchall()
        logger.info(f"Ergebnis mit Fragezeichen-Parameter: {len(rows_question_mark)} Zeilen")
        
        # Führe die Abfrage mit direktem String aus
        cursor.execute(f"SELECT * FROM Untersuchung WHERE Datum = '{test_datum}'")
        rows_direct = cursor.fetchall()
        logger.info(f"Ergebnis mit direktem String: {len(rows_direct)} Zeilen")
        
        # Überprüfe die tatsächlichen Werte in der Datum-Spalte
        cursor.execute("SELECT DISTINCT Datum FROM Untersuchung ORDER BY Datum")
        distinct_dates = cursor.fetchall()
        logger.info(f"Distinkte Datum-Werte in der Tabelle (max. 10):")
        for i, date in enumerate(distinct_dates[:10]):
            logger.info(f"  - {i+1}: '{date[0]}' (Typ: {type(date[0]).__name__})")
        
        # Überprüfe die Zeilen mit dem gesuchten Datum
        cursor.execute(f"SELECT * FROM Untersuchung WHERE Datum = '{test_datum}'")
        matching_rows = cursor.fetchall()
        if matching_rows:
            logger.info(f"Gefundene Zeilen für Datum={test_datum}: {len(matching_rows)}")
            # Zeige die ersten 3 Zeilen
            for i, row in enumerate(matching_rows[:3]):
                logger.info(f"Zeile {i+1}: UntersuchungID={row.UntersuchungID}, Datum={row.Datum}")
        else:
            logger.warning(f"Keine Zeilen für Datum={test_datum} gefunden!")
        
        # Schließe die Verbindung
        cursor.close()
        conn.close()
        
        return {
            "success": True,
            "database": current_db,
            "table_exists": table_exists,
            "rows_with_question_mark": len(rows_question_mark),
            "rows_with_direct_string": len(rows_direct),
            "distinct_dates_count": len(distinct_dates)
        }
    except Exception as e:
        logger.error(f"Fehler beim direkten DB-Test: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }

def debug_database_service():
    """Debuggt den DatabaseService mit detaillierten Informationen"""
    try:
        from services.database_service import DatabaseService
        
        # Initialisiere den DatabaseService
        db_service = DatabaseService(server="SQL-KI\\SQL_KI", database="SuPDatabase")
        
        # Überprüfe die aktuelle Datenbank
        logger.info("Überprüfe aktuelle Datenbank...")
        current_db = db_service.execute_query("SELECT DB_NAME() AS CurrentDB", {})
        if current_db and 'rows' in current_db and len(current_db['rows']) > 0:
            logger.info(f"Aktuelle Datenbank: {current_db['rows'][0][0]}")
        
        # Wechsle zur SQLHK-Datenbank
        logger.info("Wechsle zur SQLHK-Datenbank...")
        change_result = db_service.change_database("SQLHK")
        logger.info(f"Datenbankwechsel-Ergebnis: {change_result}")
        
        # Überprüfe die aktuelle Datenbank nach dem Wechsel
        current_db_after = db_service.execute_query("SELECT DB_NAME() AS CurrentDB", {})
        if current_db_after and 'rows' in current_db_after and len(current_db_after['rows']) > 0:
            logger.info(f"Aktuelle Datenbank nach Wechsel: {current_db_after['rows'][0][0]}")
        
        # Teste verschiedene Abfragemethoden mit Datum-Filter
        test_datum = "31.07.2025"
        
        # Methode 1: Mit Dictionary-Parameter
        logger.info(f"Teste Abfrage mit Dictionary-Parameter: datum={test_datum}")
        result_dict = db_service.execute_query(
            "SELECT * FROM Untersuchung WHERE Datum = :datum",
            {"datum": test_datum}
        )
        if result_dict:
            logger.info(f"Ergebnis mit Dictionary-Parameter: {result_dict.get('rowCount', 0)} Zeilen")
        
        # Methode 2: Mit Listen-Parameter (sollte jetzt funktionieren)
        logger.info(f"Teste Abfrage mit Listen-Parameter: datum={test_datum}")
        result_list = db_service.execute_query(
            "SELECT * FROM Untersuchung WHERE Datum = ?",
            [test_datum]
        )
        if result_list:
            logger.info(f"Ergebnis mit Listen-Parameter: {result_list.get('rowCount', 0)} Zeilen")
        
        # Methode 3: Mit direktem String im SQL
        logger.info(f"Teste Abfrage mit direktem String im SQL: datum={test_datum}")
        result_direct = db_service.execute_query(
            f"SELECT * FROM Untersuchung WHERE Datum = '{test_datum}'",
            {}
        )
        if result_direct:
            logger.info(f"Ergebnis mit direktem String im SQL: {result_direct.get('rowCount', 0)} Zeilen")
        
        return {
            "success": True,
            "dict_param_count": result_dict.get('rowCount', 0) if result_dict else 0,
            "list_param_count": result_list.get('rowCount', 0) if result_list else 0,
            "direct_string_count": result_direct.get('rowCount', 0) if result_direct else 0
        }
    except Exception as e:
        logger.error(f"Fehler beim Debuggen des DatabaseService: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }

def debug_untersuchung_service():
    """Debuggt den UntersuchungService mit detaillierten Informationen"""
    try:
        from services.database_service import DatabaseService
        from services.untersuchung_service import UntersuchungService
        
        # Initialisiere die Services
        db_service = DatabaseService(server="SQL-KI\\SQL_KI", database="SuPDatabase")
        untersuchung_service = UntersuchungService(db_service)
        
        # Überprüfe die Konfiguration des UntersuchungService
        logger.info(f"UntersuchungService Konfiguration:")
        logger.info(f"  - Datenbank: {untersuchung_service.db_name}")
        logger.info(f"  - Tabelle: {untersuchung_service.table_name}")
        
        # Teste die find_untersuchung-Methode mit verschiedenen Filtern
        test_datum = "31.07.2025"
        
        # Test 1: Mit Datum-Filter
        logger.info(f"Test 1: find_untersuchung mit Datum={test_datum}")
        result_datum = untersuchung_service.find_untersuchung({"Datum": test_datum})
        logger.info(f"Ergebnis mit Datum-Filter: {len(result_datum) if result_datum else 'None'} Untersuchungen")
        
        # Test 2: Mit UntersuchungID-Filter (falls vorhanden)
        logger.info("Test 2: find_untersuchung mit UntersuchungID=1")
        result_id = untersuchung_service.find_untersuchung({"UntersuchungID": 1})
        logger.info(f"Ergebnis mit UntersuchungID-Filter: {len(result_id) if result_id else 'None'} Untersuchungen")
        
        # Test 3: Ohne Filter
        logger.info("Test 3: find_untersuchung ohne Filter")
        result_no_filter = untersuchung_service.find_untersuchung({})
        logger.info(f"Ergebnis ohne Filter: {len(result_no_filter) if result_no_filter else 'None'} Untersuchungen")
        
        # Überprüfe die SQL-Generierung in find_untersuchung
        # Dies erfordert eine Anpassung der find_untersuchung-Methode, um die generierte SQL-Abfrage zu loggen
        
        return {
            "success": True,
            "datum_filter_count": len(result_datum) if result_datum else 0,
            "id_filter_count": len(result_id) if result_id else 0,
            "no_filter_count": len(result_no_filter) if result_no_filter else 0
        }
    except Exception as e:
        logger.error(f"Fehler beim Debuggen des UntersuchungService: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }

def main():
    """Hauptfunktion für das Debug-Skript"""
    logger.info("=== Detailliertes Debug-Skript für die Untersuchungs-API ===\n")
    
    # 1. Direkter Datenbanktest
    logger.info("1. Führe direkten Datenbanktest durch...")
    db_result = direkter_db_test()
    logger.info(f"Direkter DB-Test Ergebnis: {json.dumps(db_result, indent=2)}\n")
    
    # 2. Debug des DatabaseService
    logger.info("2. Führe Debug des DatabaseService durch...")
    db_service_result = debug_database_service()
    logger.info(f"DatabaseService Debug Ergebnis: {json.dumps(db_service_result, indent=2)}\n")
    
    # 3. Debug des UntersuchungService
    logger.info("3. Führe Debug des UntersuchungService durch...")
    untersuchung_service_result = debug_untersuchung_service()
    logger.info(f"UntersuchungService Debug Ergebnis: {json.dumps(untersuchung_service_result, indent=2)}\n")
    
    # Speichere alle Ergebnisse für detaillierte Analyse
    with open("debug_detail_results.json", "w", encoding="utf-8") as f:
        json.dump({
            "db_test": db_result,
            "db_service": db_service_result,
            "untersuchung_service": untersuchung_service_result
        }, f, cls=DecimalEncoder, ensure_ascii=False, indent=2)
    
    logger.info("Debug-Ergebnisse wurden in debug_detail_results.json gespeichert.")

if __name__ == "__main__":
    main()

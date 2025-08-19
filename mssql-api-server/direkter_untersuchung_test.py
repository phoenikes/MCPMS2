"""
Direktes Testskript für Untersuchungsdaten aus der SQLHK-Datenbank.
Dieses Skript umgeht die API und greift direkt auf die Datenbank zu.
"""
import pyodbc
import json
from datetime import datetime
from decimal import Decimal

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

def get_untersuchungen(datum=None):
    """Holt Untersuchungen aus der Datenbank mit optionalem Datumsfilter"""
    conn = get_connection()
    cursor = conn.cursor()
    
    sql = "SELECT * FROM Untersuchung"
    params = []
    
    if datum:
        sql += " WHERE Datum = ?"
        params.append(datum)
    
    print(f"Ausführung von SQL: {sql} mit Parametern: {params}")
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

if __name__ == "__main__":
    # Teste mit dem Datum 31.07.2025
    test_datum = "31.07.2025"
    result = get_untersuchungen(test_datum)
    
    print(f"Gefundene Untersuchungen: {result['count']}")
    
    # Ausgabe der ersten 5 Ergebnisse
    for i, item in enumerate(result['data'][:5]):
        print(f"\nUntersuchung {i+1}:")
        for key, value in item.items():
            print(f"  {key}: {value}")
    
    # Speichere das vollständige Ergebnis in einer JSON-Datei
    # Eigener JSON-Encoder für Decimal-Werte
    class DecimalEncoder(json.JSONEncoder):
        def default(self, obj):
            if isinstance(obj, Decimal):
                return float(obj)
            return super(DecimalEncoder, self).default(obj)
    
    with open("untersuchungen_ergebnis.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, cls=DecimalEncoder)
    
    print("\nVollständiges Ergebnis wurde in 'untersuchungen_ergebnis.json' gespeichert.")

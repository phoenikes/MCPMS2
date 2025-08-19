"""
Vergleichstest zwischen direktem Datenbankzugriff und API-Aufruf.
"""
import pyodbc
import requests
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

def get_untersuchungen_direkt(datum=None):
    """Holt Untersuchungen direkt aus der Datenbank mit optionalem Datumsfilter"""
    conn = get_connection()
    cursor = conn.cursor()
    
    sql = "SELECT * FROM Untersuchung"
    params = []
    
    if datum:
        sql += " WHERE Datum = ?"
        params.append(datum)
    
    print(f"Direkte DB-Abfrage: {sql} mit Parametern: {params}")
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
    
    print(f"API-Abfrage: {url} mit Parametern: {params}")
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"API-Fehler: {response.status_code} - {response.text}")
        return {
            "success": False,
            "error": f"API-Fehler: {response.status_code}",
            "count": 0,
            "data": []
        }

def vergleiche_ergebnisse(direkt_ergebnis, api_ergebnis):
    """Vergleicht die Ergebnisse der direkten Abfrage mit der API-Abfrage"""
    print("\n--- Vergleich der Ergebnisse ---")
    print(f"Direkte DB-Abfrage: {direkt_ergebnis['count']} Ergebnisse")
    print(f"API-Abfrage: {api_ergebnis['count']} Ergebnisse")
    
    if direkt_ergebnis['count'] != api_ergebnis['count']:
        print("FEHLER: Unterschiedliche Anzahl von Ergebnissen!")
    else:
        print("OK: Gleiche Anzahl von Ergebnissen")
    
    # Überprüfe, ob die API-Daten in den direkten Daten enthalten sind
    if api_ergebnis['count'] > 0:
        api_ids = [item.get('UntersuchungID') for item in api_ergebnis['data']]
        direkt_ids = [item.get('UntersuchungID') for item in direkt_ergebnis['data']]
        
        print(f"API-IDs: {api_ids[:5]}...")
        print(f"Direkte DB-IDs: {direkt_ids[:5]}...")
        
        missing_ids = [id for id in api_ids if id not in direkt_ids]
        if missing_ids:
            print(f"FEHLER: {len(missing_ids)} IDs in API-Ergebnissen, aber nicht in direkten DB-Ergebnissen")
        else:
            print("OK: Alle API-IDs sind auch in den direkten DB-Ergebnissen enthalten")
    
    # Überprüfe, ob die direkten Daten in den API-Daten enthalten sind
    if direkt_ergebnis['count'] > 0:
        api_ids = [item.get('UntersuchungID') for item in api_ergebnis['data']]
        direkt_ids = [item.get('UntersuchungID') for item in direkt_ergebnis['data']]
        
        missing_ids = [id for id in direkt_ids if id not in api_ids]
        if missing_ids:
            print(f"FEHLER: {len(missing_ids)} IDs in direkten DB-Ergebnissen, aber nicht in API-Ergebnissen")
            print(f"Fehlende IDs: {missing_ids[:5]}...")
        else:
            print("OK: Alle direkten DB-IDs sind auch in den API-Ergebnissen enthalten")

if __name__ == "__main__":
    # Teste mit dem Datum 31.07.2025
    test_datum = "31.07.2025"
    
    print(f"=== Test mit Datum: {test_datum} ===\n")
    
    # Direkte Datenbankabfrage
    direkt_ergebnis = get_untersuchungen_direkt(test_datum)
    print(f"\nDirekte DB-Abfrage Ergebnis: {direkt_ergebnis['count']} Untersuchungen gefunden")
    
    # API-Abfrage
    api_ergebnis = get_untersuchungen_api(test_datum)
    print(f"\nAPI-Abfrage Ergebnis: {api_ergebnis['count']} Untersuchungen gefunden")
    
    # Vergleiche die Ergebnisse
    vergleiche_ergebnisse(direkt_ergebnis, api_ergebnis)
    
    # Speichere die Ergebnisse für detaillierte Analyse
    with open("direkte_abfrage_ergebnis.json", "w", encoding="utf-8") as f:
        json.dump(direkt_ergebnis, f, ensure_ascii=False, indent=2)
    
    with open("api_abfrage_ergebnis.json", "w", encoding="utf-8") as f:
        json.dump(api_ergebnis, f, ensure_ascii=False, indent=2)
    
    print("\nErgebnisse wurden in 'direkte_abfrage_ergebnis.json' und 'api_abfrage_ergebnis.json' gespeichert.")

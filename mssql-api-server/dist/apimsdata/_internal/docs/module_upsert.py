"""
Dokumentation für die Upsert-API

Diese Datei enthält Beispiele für die Verwendung der Upsert-API,
die prüft, ob ein Datensatz existiert und zurückgibt, ob ein Update oder Insert durchgeführt werden sollte.

Die API ist besonders nützlich für Anwendungsfälle, in denen vor einer Datenbankoperation
geprüft werden muss, ob ein Datensatz bereits existiert.
"""
import requests
import json
import logging
from typing import Dict, Any, List, Optional
from pprint import pprint

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Konfiguration
BASE_URL = "http://localhost:7007"

def check_upsert_data(table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], 
                     key_fields: List[str], database: str = None, identity_columns: List[str] = None) -> Dict[str, Any]:
    """
    Prüft, ob ein Datensatz existiert und gibt zurück, ob ein Update oder Insert durchgeführt werden sollte
    
    Args:
        table: Name der Tabelle
        search_fields: Dictionary mit Suchfeldern und -werten
        update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
        key_fields: Liste der Schlüsselfelder für die Suche
        database: Optional, Name der Datenbank
        identity_columns: Optional, Liste der Identity-Spalten
        
    Returns:
        Dictionary mit Informationen zur Operation (update/insert) und dem Abfrageergebnis
        
    Rückgabewerte:
        - success: True, wenn die Operation erfolgreich war
        - operation: "update" oder "insert", je nachdem, ob der Datensatz existiert
        - operation_code: 1 für Update, 2 für Insert
        - table: Name der Tabelle
        - result: Liste der gefundenen Datensätze (leer, wenn keine gefunden wurden)
    """
    url = f"{BASE_URL}/api/check_upsert_data"
    payload = {
        "table": table,
        "search_fields": search_fields,
        "update_fields": update_fields,
        "key_fields": key_fields
    }
    
    if database:
        payload["database"] = database
        
    if identity_columns:
        payload["identity_columns"] = identity_columns
        
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        return response.json()
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return {"success": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return {"success": False, "error": str(e)}

def perform_upsert(table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], 
                  key_fields: List[str], database: str = None, identity_columns: List[str] = None) -> Dict[str, Any]:
    """
    Führt einen Upsert-Vorgang durch (Update, wenn der Datensatz existiert, sonst Insert)
    
    Diese Funktion verwendet die neue upsert_data-API, die automatisch prüft, ob ein Datensatz
    existiert und dann entsprechend ein Update oder Insert durchführt.
    
    Args:
        table: Name der Tabelle
        search_fields: Dictionary mit Suchfeldern und -werten
        update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
        key_fields: Liste der Schlüsselfelder für die Suche
        database: Optional, Name der Datenbank
        identity_columns: Optional, Liste der Identity-Spalten
        
    Returns:
        Dictionary mit Informationen zur durchgeführten Operation:
        - success: True, wenn die Operation erfolgreich war
        - operation: "update" oder "insert", je nachdem, welche Operation durchgeführt wurde
        - operation_code: 1 für Update, 2 für Insert
        - table: Name der Tabelle
        - affected_rows: Anzahl der betroffenen Zeilen
        - result: Liste der aktualisierten Datensätze (bei Update) oder leer (bei Insert)
    """
    # Importiere die upsert_data-Funktion aus dem übergeordneten Modul
    from APIs import upsert_data as api_upsert
    
    # Rufe die upsert_data-API auf
    result = api_upsert(
        table=table,
        search_fields=search_fields,
        update_fields=update_fields,
        key_fields=key_fields,
        database=database,
        identity_columns=identity_columns
    )
    
    if result.get('success'):
        # Füge eine zusätzliche Nachricht hinzu
        if result['operation'] == 'update':
            result['message'] = f"Datensatz in Tabelle '{table}' erfolgreich aktualisiert"
        else:
            result['message'] = f"Datensatz in Tabelle '{table}' erfolgreich eingefügt"
    
    return result

# Beispiele für die Verwendung der API
if __name__ == "__main__":
    # Beispiel 1: Prüfen, ob ein Datensatz existiert
    upsert_data = {
        "table": "Sitze",
        "database": "SuPDatabase",
        "search_fields": {"ID": 4},
        "update_fields": {"Abschlag": "Test"},
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    
    result = check_upsert_data(**upsert_data)
    
    print("Beispiel 1: Prüfen, ob ein Datensatz existiert")
    print("-" * 50)
    if result.get('success'):
        print(f"Operation: {result['operation']} (Code: {result['operation_code']})")
        if result['operation'] == 'update':
            print("Datensatz existiert bereits und sollte aktualisiert werden")
        else:
            print("Datensatz existiert nicht und sollte eingefügt werden")
        
        print("\nGefundene Datensätze:")
        pprint(result['result'])
    else:
        print(f"Fehler: {result.get('error')}")
    
    print("\n")
    
    # Beispiel 2: Upsert-Vorgang durchführen
    upsert_data = {
        "table": "Sitze",
        "database": "SuPDatabase",
        "search_fields": {"ID": 5},
        "update_fields": {"Abschlag": "Neuer Test"},
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    
    print("Beispiel 2: Upsert-Vorgang durchführen")
    print("-" * 50)
    result = perform_upsert(**upsert_data)
    
    if result.get('success'):
        print(f"Operation: {result['operation']} (Code: {result['operation_code']})")
        print(f"Betroffene Zeilen: {result.get('affected_rows', 0)}")
        print(f"Meldung: {result.get('message')}")
    else:
        print(f"Fehler: {result.get('error')}")


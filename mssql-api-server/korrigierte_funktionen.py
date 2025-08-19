"""
Korrigierte Funktionen für APIs.py

Diese Datei enthält die korrigierten Versionen der Funktionen check_upsert_data und upsert_data
für die MSSQL Upsert API. Die Korrekturen beheben Probleme mit der Validierung von Pflichtfeldern
und Datentypen.

Anleitung:
1. Ersetzen Sie die Funktionen check_upsert_data und upsert_data in APIs.py durch die hier definierten Funktionen.
2. Führen Sie die Tests erneut aus, um zu überprüfen, ob die Probleme behoben wurden.
"""

def check_upsert_data(table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], 
                   key_fields: List[str], database: str = None, identity_columns: List[str] = None) -> Dict[str, Any]:
    """
    Prüft, ob ein Datensatz existiert und gibt zurück, ob ein Update oder Insert durchgeführt werden sollte.
    Validiert außerdem Pflichtfelder und Datentypen für Insert-Operationen.
    
    Args:
        table: Name der Tabelle, in der die Operation durchgeführt werden soll
        search_fields: Dictionary mit Suchfeldern und -werten, z.B. {"ID": 100, "Name": "Test"}
        update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
        key_fields: Liste der Schlüsselfelder für die Suche (Primärschlüssel oder eindeutige Felder)
        database: Optional, Name der Datenbank (falls nicht die aktuelle Datenbank verwendet werden soll)
        identity_columns: Optional, Liste der Identity-Spalten (wichtig für INSERT-Operationen)
        
    Returns:
        Dictionary mit folgenden Schlüsseln:
        - success: True, wenn die Prüfung erfolgreich war
        - operation: "update" oder "insert", je nachdem, welche Operation durchgeführt werden sollte
        - operation_code: 1 für Update, 2 für Insert
        - table: Name der Tabelle
        - result: Liste der gefundenen Datensätze (bei Update) oder leer (bei Insert)
        - missing_fields: Liste der fehlenden Pflichtfelder (nur bei Insert mit fehlenden Feldern)
        - type_errors: Dictionary mit Feldnamen und Fehlermeldungen (nur bei Insert mit ungültigen Datentypen)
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
        
        # Hole das JSON-Ergebnis, auch wenn der Statuscode ein Fehler ist
        result = response.json()
        
        # Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind
        if 'missing_fields' not in result:
            result['missing_fields'] = []
            
        if 'type_errors' not in result:
            result['type_errors'] = {}
        
        # Wenn der Statuscode 400 ist, bedeutet das, dass die Validierung fehlgeschlagen ist
        if response.status_code == 400:
            logger.warning(f"Validierungsfehler: {result.get('error', 'Unbekannter Fehler')}")
            # Stelle sicher, dass success auf False gesetzt ist
            result['success'] = False
            return result
            
        # Für andere Fehler
        response.raise_for_status()
        
        # Prüfe, ob die Antwort einen Fehler enthält
        if not result.get('success', True):
            logger.warning(f"API-Fehler: {result.get('error', 'Unbekannter Fehler')}")
            # Gib den Fehler zurück, damit die Tests ihn erkennen können
            return result
        
        return result
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return {"success": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return {"success": False, "error": str(e)}


def upsert_data(table: str, search_fields: Dict[str, Any], update_fields: Dict[str, Any], 
               key_fields: List[str], database: str = None, identity_columns: List[str] = None) -> Dict[str, Any]:
    """
    Führt eine Upsert-Operation (Update oder Insert) basierend auf den übergebenen Daten durch.
    
    Diese Funktion prüft zunächst, ob ein Datensatz mit den angegebenen Suchkriterien existiert,
    und führt dann je nach Ergebnis ein UPDATE oder INSERT durch. Vor dem Insert werden Pflichtfelder
    und Datentypen validiert.
    
    Args:
        table: Name der Tabelle, in der die Operation durchgeführt werden soll
        search_fields: Dictionary mit Suchfeldern und -werten, z.B. {"ID": 100, "Name": "Test"}
        update_fields: Dictionary mit zu aktualisierenden Feldern und Werten
        key_fields: Liste der Schlüsselfelder für die Suche (Primärschlüssel oder eindeutige Felder)
        database: Optional, Name der Datenbank (falls nicht die aktuelle Datenbank verwendet werden soll)
        identity_columns: Optional, Liste der Identity-Spalten (wichtig für INSERT-Operationen)
        
    Returns:
        Dictionary mit folgenden Schlüsseln:
        - success: True, wenn die Operation erfolgreich war
        - operation: "update" oder "insert", je nachdem, welche Operation durchgeführt wurde
        - operation_code: 1 für Update, 2 für Insert
        - table: Name der Tabelle
        - affected_rows: Anzahl der betroffenen Zeilen
        - result: Liste der aktualisierten Datensätze (bei Update) oder leer (bei Insert)
    """
    # Zuerst prüfen wir, ob der Datensatz existiert und validieren die Daten
    check_result = check_upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
    
    # Wenn die Prüfung fehlschlägt, geben wir den Fehler zurück
    if not check_result.get('success', True):
        logger.warning(f"Validierungsfehler: {check_result.get('error', 'Unbekannter Fehler')}")
        return check_result
    
    # Wenn es sich um einen Insert handelt
    if check_result.get('operation') == 'insert':
        # Prüfe auf fehlende Pflichtfelder
        if check_result.get('missing_fields') and len(check_result.get('missing_fields', [])) > 0:
            error_msg = f"Fehlende Pflichtfelder: {', '.join(check_result['missing_fields'])}"
            logger.warning(error_msg)
            return {"success": False, "error": error_msg, "missing_fields": check_result['missing_fields'], "operation": "insert", "operation_code": 2, "table": table}
        
        # Prüfe auf Typfehler
        if check_result.get('type_errors') and len(check_result.get('type_errors', {})) > 0:
            error_msg = f"Ungültige Datentypen: {check_result['type_errors']}"
            logger.warning(error_msg)
            return {"success": False, "error": error_msg, "type_errors": check_result['type_errors'], "operation": "insert", "operation_code": 2, "table": table}
    
    # Wenn alles in Ordnung ist, führen wir die eigentliche Upsert-Operation durch
    url = f"{BASE_URL}/api/upsert_data"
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
        
        # Hole das JSON-Ergebnis
        result = response.json()
        
        # Prüfe, ob die Antwort einen Fehler enthält
        if not result.get('success', True):
            logger.warning(f"API-Fehler: {result.get('error', 'Unbekannter Fehler')}")
            # Gib den Fehler zurück, damit die Tests ihn erkennen können
            return result
        
        return result
            
    except requests.RequestException as e:
        logger.error(f"API-Kommunikationsfehler: {str(e)}")
        return {"success": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        return {"success": False, "error": str(e)}

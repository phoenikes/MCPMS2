"""
Dokumentation und Beispiele für die MS SQL Server API

Diese Datei enthält Dokumentation und Beispiele für die Verwendung der MS SQL Server API,
insbesondere für die dynamische Datenbankauswahl.
"""

import requests
import json
from typing import Dict, List, Any, Optional, Union


class MSSQLApiClient:
    """
    Client für die MS SQL Server API
    
    Diese Klasse bietet eine einfache Schnittstelle zur MS SQL Server API
    und unterstützt die dynamische Datenbankauswahl.
    """
    
    def __init__(self, base_url: str = "http://localhost:7007"):
        """
        Initialisiert den API-Client
        
        Args:
            base_url: Basis-URL der API (Standard: http://localhost:7007)
        """
        self.base_url = base_url
        self.current_database = None
    
    def list_databases(self) -> List[Dict[str, Any]]:
        """
        Listet alle verfügbaren Datenbanken auf
        
        Returns:
            Liste der Datenbanken mit Details
        """
        url = f"{self.base_url}/api/list_databases"
        response = requests.get(url)
        response.raise_for_status()
        
        result = response.json()
        return result.get("databases", [])
    
    def change_database(self, database_name: str) -> Dict[str, Any]:
        """
        Wechselt die aktive Datenbank
        
        Args:
            database_name: Name der Datenbank
            
        Returns:
            Ergebnis des Datenbankwechsels
        """
        url = f"{self.base_url}/api/change_database"
        payload = {"database": database_name}
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        if result.get("success"):
            self.current_database = database_name
        
        return result
    
    def execute_query(self, query: str, database: Optional[str] = None) -> Dict[str, Any]:
        """
        Führt eine SQL-Abfrage aus
        
        Args:
            query: SQL-Abfrage
            database: Optional, Name der Datenbank für diese Abfrage
            
        Returns:
            Ergebnis der Abfrage
        """
        url = f"{self.base_url}/api/execute_sql"
        payload = {"query": query}
        
        if database:
            payload["database"] = database
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        return response.json()
    
    def list_tables(self, database: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Listet alle Tabellen in der aktuellen oder angegebenen Datenbank auf
        
        Args:
            database: Optional, Name der Datenbank
            
        Returns:
            Liste der Tabellen
        """
        url = f"{self.base_url}/api/list_tables"
        payload = {}
        
        if database:
            payload["database"] = database
        
        if payload:
            response = requests.post(url, json=payload)
        else:
            response = requests.get(url)
        
        response.raise_for_status()
        result = response.json()
        
        return result.get("tables", [])
    
    def describe_table(self, table_name: str, database: Optional[str] = None) -> Dict[str, Any]:
        """
        Beschreibt eine Tabelle
        
        Args:
            table_name: Name der Tabelle
            database: Optional, Name der Datenbank
            
        Returns:
            Tabellenbeschreibung
        """
        url = f"{self.base_url}/api/describe_table"
        payload = {"tableName": table_name}
        
        if database:
            payload["database"] = database
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        return response.json()


class MCPSQLClient:
    """
    Client für die MS SQL Server API im MCP-Format
    
    Diese Klasse bietet eine einfache Schnittstelle zur MS SQL Server API
    im MCP-Format und unterstützt die dynamische Datenbankauswahl.
    """
    
    def __init__(self, base_url: str = "http://localhost:7007"):
        """
        Initialisiert den API-Client
        
        Args:
            base_url: Basis-URL der API (Standard: http://localhost:7007)
        """
        self.base_url = base_url
        self.current_database = None
    
    def change_database(self, database_name: str) -> Dict[str, Any]:
        """
        Wechselt die aktive Datenbank
        
        Args:
            database_name: Name der Datenbank
            
        Returns:
            Ergebnis des Datenbankwechsels
        """
        url = f"{self.base_url}/tools/change_database"
        payload = {"database": database_name}
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        if "content" in result and len(result["content"]) > 0:
            content_text = result["content"][0].get("text", "{}")
            result_data = json.loads(content_text)
            
            if result_data.get("success"):
                self.current_database = database_name
            
            return result_data
        
        return {"success": False, "error": "Unerwartetes Antwortformat"}
    
    def execute_query(self, query: str, database: Optional[str] = None) -> Dict[str, Any]:
        """
        Führt eine SQL-Abfrage aus
        
        Args:
            query: SQL-Abfrage
            database: Optional, Name der Datenbank für diese Abfrage
            
        Returns:
            Ergebnis der Abfrage
        """
        url = f"{self.base_url}/tools/execute_sql"
        payload = {"sql": query}
        
        if database:
            payload["database"] = database
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        if "content" in result and len(result["content"]) > 0:
            content_text = result["content"][0].get("text", "{}")
            return json.loads(content_text)
        
        return {"success": False, "error": "Unerwartetes Antwortformat"}


# Beispiele für die Verwendung der API

def beispiel_standard_api():
    """Beispiel für die Verwendung der Standard-API"""
    print("=== Beispiel: Standard-API ===")
    
    # Client initialisieren
    client = MSSQLApiClient()
    
    # Datenbanken auflisten
    print("\n1. Datenbanken auflisten:")
    databases = client.list_databases()
    for db in databases[:5]:  # Zeige die ersten 5 Datenbanken
        print(f"  - {db.get('name')}")
    
    # Datenbank wechseln (erste Datenbank aus der Liste)
    if databases:
        test_db = databases[0].get('name')
        print(f"\n2. Datenbank wechseln zu {test_db}:")
        result = client.change_database(test_db)
        print(f"  - Ergebnis: {result.get('message', result.get('error', 'Unbekannt'))}")
        
        # Tabellen in der neuen Datenbank auflisten
        print(f"\n3. Tabellen in {test_db} auflisten:")
        tables = client.list_tables()
        for table in tables[:5]:  # Zeige die ersten 5 Tabellen
            print(f"  - {table.get('TABLE_SCHEMA')}.{table.get('TABLE_NAME')}")
        
        # SQL-Abfrage in der aktuellen Datenbank ausführen
        print("\n4. SQL-Abfrage in der aktuellen Datenbank ausführen:")
        query_result = client.execute_query("SELECT DB_NAME() as current_db")
        if query_result.get('success'):
            print(f"  - Aktuelle Datenbank: {query_result.get('rows', [{}])[0].get('current_db', 'Unbekannt')}")
        else:
            print(f"  - Fehler: {query_result.get('error', 'Unbekannt')}")
        
        # SQL-Abfrage in einer anderen Datenbank ausführen
        if len(databases) > 1:
            other_db = databases[1].get('name')
            print(f"\n5. SQL-Abfrage in einer anderen Datenbank ({other_db}) ausführen:")
            query_result = client.execute_query("SELECT DB_NAME() as current_db", database=other_db)
            if query_result.get('success'):
                print(f"  - Temporäre Datenbank: {query_result.get('rows', [{}])[0].get('current_db', 'Unbekannt')}")
            else:
                print(f"  - Fehler: {query_result.get('error', 'Unbekannt')}")


def beispiel_mcp_api():
    """Beispiel für die Verwendung der MCP-API"""
    print("\n=== Beispiel: MCP-API ===")
    
    # Client initialisieren
    client = MCPSQLClient()
    
    # Datenbank wechseln
    print("\n1. Datenbank wechseln zu 'master':")
    result = client.change_database("master")
    print(f"  - Ergebnis: {result.get('message', result.get('error', 'Unbekannt'))}")
    
    # SQL-Abfrage in der aktuellen Datenbank ausführen
    print("\n2. SQL-Abfrage in der aktuellen Datenbank ausführen:")
    query_result = client.execute_query("SELECT DB_NAME() as current_db")
    if query_result.get('success'):
        print(f"  - Aktuelle Datenbank: {query_result.get('rows', [{}])[0].get('current_db', 'Unbekannt')}")
    else:
        print(f"  - Fehler: {query_result.get('error', 'Unbekannt')}")
    
    # SQL-Abfrage in einer anderen Datenbank ausführen
    print("\n3. SQL-Abfrage in einer anderen Datenbank (tempdb) ausführen:")
    query_result = client.execute_query("SELECT DB_NAME() as current_db", database="tempdb")
    if query_result.get('success'):
        print(f"  - Temporäre Datenbank: {query_result.get('rows', [{}])[0].get('current_db', 'Unbekannt')}")
    else:
        print(f"  - Fehler: {query_result.get('error', 'Unbekannt')}")


if __name__ == "__main__":
    try:
        beispiel_standard_api()
        beispiel_mcp_api()
    except Exception as e:
        print(f"Fehler: {str(e)}")

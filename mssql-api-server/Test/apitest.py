"""
API-Testskript für MS SQL Server API

Dieses Skript testet alle API-Endpunkte des MS SQL Server API-Servers.
Es kann als eigenständiges Skript ausgeführt werden oder als Teil eines automatisierten Testprozesses.
"""
import requests
import json
import time
import sys
import logging
from typing import Dict, Any, List, Tuple

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Konfiguration
BASE_URL = "http://localhost:7007"
TIMEOUT = 10  # Timeout in Sekunden

class APITester:
    """Klasse zum Testen der MS SQL Server API"""
    
    def __init__(self, base_url: str = BASE_URL, timeout: int = TIMEOUT):
        """Initialisiert den API-Tester"""
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.test_results: List[Dict[str, Any]] = []
        
    def _make_request(self, method: str, endpoint: str, data: Dict = None) -> Tuple[Dict, int]:
        """
        Führt eine HTTP-Anfrage aus
        
        Args:
            method: HTTP-Methode (GET, POST, etc.)
            endpoint: API-Endpunkt
            data: Anfragedaten (für POST, PUT)
            
        Returns:
            Tuple aus Antwortdaten und Statuscode
        """
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, timeout=self.timeout, headers=headers)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, timeout=self.timeout, headers=headers)
            else:
                raise ValueError(f"Nicht unterstützte HTTP-Methode: {method}")
                
            if response.status_code == 200:
                return response.json(), response.status_code
            else:
                logger.warning(f"Fehler bei {method} {endpoint}: {response.status_code}")
                try:
                    return response.json(), response.status_code
                except:
                    return {"error": "Keine JSON-Antwort"}, response.status_code
                    
        except requests.exceptions.ConnectionError:
            logger.error(f"Verbindungsfehler: Konnte keine Verbindung zu {url} herstellen")
            return {"error": "Verbindungsfehler"}, 503
        except requests.exceptions.Timeout:
            logger.error(f"Timeout: Anfrage an {url} hat das Zeitlimit überschritten")
            return {"error": "Timeout"}, 504
        except Exception as e:
            logger.error(f"Unerwarteter Fehler bei {method} {endpoint}: {str(e)}")
            return {"error": str(e)}, 500
    
    def _log_test_result(self, test_name: str, endpoint: str, method: str, 
                         status_code: int, response: Dict, success: bool, data: Dict = None) -> None:
        """Protokolliert ein Testergebnis"""
        result = {
            "test_name": test_name,
            "endpoint": endpoint,
            "method": method,
            "status_code": status_code,
            "response": response,
            "success": success,
            "request_data": data
        }
        self.test_results.append(result)
        
        status = "ERFOLG" if success else "FEHLER"
        logger.info(f"[{status}] {test_name}: {method} {endpoint} - Status: {status_code}")
        
    def test_root_endpoint(self) -> bool:
        """Testet den Root-Endpunkt"""
        response, status_code = self._make_request("GET", "/")
        success = status_code == 200 and "endpoints" in response
        self._log_test_result("Root-Endpunkt", "/", "GET", status_code, response, success)
        return success
        
    def test_health_check(self) -> bool:
        """Testet den Health-Check-Endpunkt"""
        response, status_code = self._make_request("GET", "/health")
        success = status_code == 200 and response.get("status") == "healthy"
        self._log_test_result("Health-Check", "/health", "GET", status_code, response, success)
        return success
        
    def test_database_health(self) -> bool:
        """Testet den Datenbank-Health-Check-Endpunkt"""
        response, status_code = self._make_request("GET", "/health/database")
        # Auch wenn die Datenbank nicht erreichbar ist, sollte der Endpunkt antworten
        success = status_code in [200, 503] and "status" in response
        self._log_test_result("Datenbank-Health", "/health/database", "GET", status_code, response, success)
        return success
        
    def test_api_tools(self) -> bool:
        """Testet den API-Tools-Endpunkt"""
        response, status_code = self._make_request("GET", "/api/tools")
        success = status_code == 200 and "tools" in response
        self._log_test_result("API-Tools", "/api/tools", "GET", status_code, response, success)
        return success
        
    def test_list_databases(self) -> bool:
        """Testet den List-Databases-Endpunkt"""
        # GET-Methode testen
        response_get, status_code_get = self._make_request("GET", "/api/list_databases")
        success_get = status_code_get == 200 and "databases" in response_get
        self._log_test_result("List-Databases (GET)", "/api/list_databases", "GET", 
                             status_code_get, response_get, success_get)
        
        # POST-Methode testen
        response_post, status_code_post = self._make_request("POST", "/api/list_databases", {})
        success_post = status_code_post == 200 and "databases" in response_post
        self._log_test_result("List-Databases (POST)", "/api/list_databases", "POST", 
                             status_code_post, response_post, success_post, {})
        
        return success_get and success_post
        
    def test_list_tables(self) -> bool:
        """Testet den List-Tables-Endpunkt"""
        # GET-Methode testen
        response_get, status_code_get = self._make_request("GET", "/api/list_tables")
        success_get = status_code_get == 200 and "tables" in response_get
        self._log_test_result("List-Tables (GET)", "/api/list_tables", "GET", 
                             status_code_get, response_get, success_get)
        
        # POST-Methode testen
        data = {"database": "SuPDatabase"}
        response_post, status_code_post = self._make_request("POST", "/api/list_tables", data)
        success_post = status_code_post == 200 and "tables" in response_post
        self._log_test_result("List-Tables (POST)", "/api/list_tables", "POST", 
                             status_code_post, response_post, success_post, data)
        
        return success_get and success_post
        
    def test_describe_table(self) -> bool:
        """Testet den Describe-Table-Endpunkt"""
        # Zuerst Tabellen auflisten, um eine gültige Tabelle zu finden
        response_tables, _ = self._make_request("GET", "/api/list_tables")
        tables = response_tables.get("tables", [])
        
        if not tables:
            logger.warning("Keine Tabellen gefunden, Describe-Table-Test wird übersprungen")
            self._log_test_result("Describe-Table", "/api/describe_table", "POST", 
                                 0, {"error": "Keine Tabellen gefunden"}, False)
            return False
            
        # Erste Tabelle verwenden
        table_name = tables[0].get("TABLE_NAME", "")
        if not table_name:
            logger.warning("Ungültiger Tabellenname, Describe-Table-Test wird übersprungen")
            self._log_test_result("Describe-Table", "/api/describe_table", "POST", 
                                 0, {"error": "Ungültiger Tabellenname"}, False)
            return False
            
        data = {"tableName": table_name}
        response, status_code = self._make_request("POST", "/api/describe_table", data)
        success = status_code == 200 and "tableName" in response
        self._log_test_result("Describe-Table", "/api/describe_table", "POST", 
                             status_code, response, success, data)
        return success
        
    def test_execute_sql(self) -> bool:
        """Testet den Execute-SQL-Endpunkt"""
        # Einfache SELECT-Abfrage
        data = {"query": "SELECT @@VERSION as version"}
        response, status_code = self._make_request("POST", "/api/execute_sql", data)
        success = status_code == 200 and response.get("success") is True
        self._log_test_result("Execute-SQL (SELECT)", "/api/execute_sql", "POST", 
                             status_code, response, success, data)
        
        # Ungültige Abfrage
        data_invalid = {"query": "SELECT * FROM nicht_existierende_tabelle"}
        response_invalid, status_code_invalid = self._make_request("POST", "/api/execute_sql", data_invalid)
        # Erwarten, dass die Anfrage fehlschlägt, aber der Endpunkt richtig antwortet
        success_invalid = status_code_invalid == 200 and response_invalid.get("success") is False
        self._log_test_result("Execute-SQL (Ungültig)", "/api/execute_sql", "POST", 
                             status_code_invalid, response_invalid, success_invalid, data_invalid)
        
        return success and success_invalid
        
    def test_mcp_execute_sql(self) -> bool:
        """Testet den MCP-Format-Endpunkt /tools/execute_sql"""
        # Einfache SELECT-Abfrage
        data = {"sql": "SELECT @@VERSION as version"}
        response, status_code = self._make_request("POST", "/tools/execute_sql", data)
        
        # Überprüfen, ob die Antwort im MCP-Format ist
        success = status_code == 200 and "content" in response and len(response.get("content", [])) > 0
        
        if success:
            # Extrahiere das eigentliche Ergebnis aus dem MCP-Format
            content_text = response["content"][0].get("text", "{}")
            try:
                result_data = json.loads(content_text)
                success = result_data.get("success") is True
            except json.JSONDecodeError:
                success = False
                logger.error("Fehler beim Dekodieren des JSON-Strings aus dem MCP-Format")
        
        self._log_test_result("MCP-Execute-SQL (SELECT)", "/tools/execute_sql", "POST", 
                             status_code, response, success, data)
        
        # Test mit Datenbankparameter
        data_with_db = {"sql": "SELECT DB_NAME() as current_db", "database": "master"}
        response_with_db, status_code_with_db = self._make_request("POST", "/tools/execute_sql", data_with_db)
        
        success_with_db = status_code_with_db == 200 and "content" in response_with_db and len(response_with_db.get("content", [])) > 0
        
        if success_with_db:
            # Extrahiere das eigentliche Ergebnis aus dem MCP-Format
            content_text = response_with_db["content"][0].get("text", "{}")
            try:
                result_data = json.loads(content_text)
                success_with_db = result_data.get("success") is True
                
                # Überprüfen, ob die Abfrage in der richtigen Datenbank ausgeführt wurde
                if success_with_db and "rows" in result_data and len(result_data["rows"]) > 0:
                    current_db = result_data["rows"][0].get("current_db")
                    success_with_db = current_db == "master"
                    if not success_with_db:
                        logger.error(f"Falsche Datenbank: {current_db} statt master")
            except json.JSONDecodeError:
                success_with_db = False
                logger.error("Fehler beim Dekodieren des JSON-Strings aus dem MCP-Format")
        
        self._log_test_result("MCP-Execute-SQL (mit Datenbankparameter)", "/tools/execute_sql", "POST", 
                             status_code_with_db, response_with_db, success_with_db, data_with_db)
        
        return success and success_with_db
        
    def run_all_tests(self) -> Dict[str, Any]:
        """Führt alle Tests aus und gibt eine Zusammenfassung zurück"""
        logger.info("Starte API-Tests...")
        
        # Alle Tests ausführen
        tests = [
            self.test_root_endpoint,
            self.test_health_check,
            self.test_database_health,
            self.test_api_tools,
            self.test_list_databases,
            self.test_list_tables,
            self.test_describe_table,
            self.test_execute_sql,
            self.test_mcp_execute_sql
        ]
        
        results = []
        for test in tests:
            try:
                success = test()
                results.append(success)
            except Exception as e:
                logger.error(f"Fehler beim Ausführen von {test.__name__}: {str(e)}")
                results.append(False)
        
        # Zusammenfassung erstellen
        total_tests = len(tests)
        passed_tests = results.count(True)
        failed_tests = results.count(False)
        
        summary = {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": round(passed_tests / total_tests * 100, 2) if total_tests > 0 else 0,
            "test_results": self.test_results
        }
        
        logger.info(f"API-Tests abgeschlossen: {passed_tests}/{total_tests} erfolgreich ({summary['success_rate']}%)")
        
        return summary
        
    def save_results_to_file(self, filename: str = "api_test_results.json") -> None:
        """Speichert die Testergebnisse in einer Datei"""
        summary = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_tests": len(self.test_results),
            "passed_tests": sum(1 for r in self.test_results if r["success"]),
            "failed_tests": sum(1 for r in self.test_results if not r["success"]),
            "test_results": self.test_results
        }
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
            
        logger.info(f"Testergebnisse gespeichert in {filename}")

def main():
    """Hauptfunktion"""
    logger.info("MS SQL Server API-Tester wird gestartet...")
    
    # Prüfen, ob ein anderer Base-URL-Parameter übergeben wurde
    base_url = sys.argv[1] if len(sys.argv) > 1 else BASE_URL
    
    tester = APITester(base_url=base_url)
    summary = tester.run_all_tests()
    
    # Ergebnisse speichern
    tester.save_results_to_file()
    
    # Exit-Code basierend auf Testergebnissen
    if summary["failed_tests"] > 0:
        logger.error(f"{summary['failed_tests']} Tests fehlgeschlagen!")
        sys.exit(1)
    else:
        logger.info("Alle Tests erfolgreich!")
        sys.exit(0)

if __name__ == "__main__":
    main()

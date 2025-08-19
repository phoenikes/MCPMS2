"""
Test-Runner für MS SQL Server API

Dieses Skript führt alle Tests für die MS SQL Server API aus.
"""
import os
import sys
import subprocess
import logging
import json
from datetime import datetime

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_api_tests():
    """Führt die API-Tests aus"""
    logger.info("Starte API-Tests...")
    
    # Pfad zum apitest.py-Skript
    api_test_path = os.path.join(os.path.dirname(__file__), "apitest.py")
    
    try:
        # Führe das API-Test-Skript aus
        result = subprocess.run(
            [sys.executable, api_test_path],
            capture_output=True,
            text=True,
            check=True
        )
        
        logger.info("API-Tests erfolgreich abgeschlossen")
        logger.info(result.stdout)
        
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"API-Tests fehlgeschlagen: {e}")
        logger.error(e.stdout)
        logger.error(e.stderr)
        
        return False

def generate_test_report():
    """Generiert einen Testbericht"""
    logger.info("Generiere Testbericht...")
    
    # Pfad zur Ergebnisdatei
    results_path = os.path.join(os.path.dirname(__file__), "api_test_results.json")
    
    try:
        # Lese die Ergebnisdatei
        with open(results_path, "r", encoding="utf-8") as f:
            results = json.load(f)
        
        # Erstelle einen Bericht
        report_path = os.path.join(os.path.dirname(__file__), f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html")
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>MS SQL Server API Test-Bericht</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    h1 {{ color: #333; }}
                    .summary {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                    .success {{ color: green; }}
                    .failure {{ color: red; }}
                    table {{ border-collapse: collapse; width: 100%; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    th {{ background-color: #f2f2f2; }}
                    tr:nth-child(even) {{ background-color: #f9f9f9; }}
                    .details {{ margin-top: 10px; padding: 10px; background-color: #f9f9f9; border-radius: 5px; }}
                    pre {{ background-color: #eee; padding: 10px; border-radius: 3px; overflow-x: auto; }}
                </style>
            </head>
            <body>
                <h1>MS SQL Server API Test-Bericht</h1>
                <div class="summary">
                    <h2>Zusammenfassung</h2>
                    <p>Zeitstempel: {results.get('timestamp', 'Unbekannt')}</p>
                    <p>Gesamtzahl der Tests: {results.get('total_tests', 0)}</p>
                    <p>Erfolgreiche Tests: <span class="success">{results.get('passed_tests', 0)}</span></p>
                    <p>Fehlgeschlagene Tests: <span class="failure">{results.get('failed_tests', 0)}</span></p>
                    <p>Erfolgsrate: {results.get('passed_tests', 0) / results.get('total_tests', 1) * 100:.2f}%</p>
                </div>
                
                <h2>Testergebnisse</h2>
                <table>
                    <tr>
                        <th>Test</th>
                        <th>Endpunkt</th>
                        <th>Methode</th>
                        <th>Status</th>
                        <th>Statuscode</th>
                    </tr>
            """)
            
            for test in results.get('test_results', []):
                status = "Erfolgreich" if test.get('success') else "Fehlgeschlagen"
                status_class = "success" if test.get('success') else "failure"
                
                f.write(f"""
                    <tr>
                        <td>{test.get('test_name', 'Unbekannt')}</td>
                        <td>{test.get('endpoint', 'Unbekannt')}</td>
                        <td>{test.get('method', 'Unbekannt')}</td>
                        <td class="{status_class}">{status}</td>
                        <td>{test.get('status_code', 'Unbekannt')}</td>
                    </tr>
                """)
            
            f.write("""
                </table>
            </body>
            </html>
            """)
        
        logger.info(f"Testbericht generiert: {report_path}")
        return report_path
    except Exception as e:
        logger.error(f"Fehler beim Generieren des Testberichts: {str(e)}")
        return None

def main():
    """Hauptfunktion"""
    logger.info("MS SQL Server API Test-Runner wird gestartet...")
    
    # Führe die API-Tests aus
    success = run_api_tests()
    
    # Generiere einen Testbericht
    if success:
        report_path = generate_test_report()
        if report_path:
            logger.info(f"Alle Tests abgeschlossen. Testbericht: {report_path}")
        else:
            logger.warning("Tests abgeschlossen, aber Testbericht konnte nicht generiert werden.")
    else:
        logger.error("Tests fehlgeschlagen.")
        sys.exit(1)

if __name__ == "__main__":
    main()

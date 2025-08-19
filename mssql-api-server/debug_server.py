"""
Debug-Skript für den MS SQL Server API Server
Dieses Skript startet den Server mit erweitertem Logging und Fehlerbehandlung
"""
import sys
import traceback
import logging
from app import create_app

# Logging-Konfiguration für detaillierte Fehlerausgaben
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Globales Exception-Handling
def global_exception_handler(exctype, value, tb):
    """Globaler Exception-Handler für unbehandelte Ausnahmen"""
    logging.error("Unbehandelte Ausnahme:")
    logging.error(''.join(traceback.format_exception(exctype, value, tb)))
    sys.__excepthook__(exctype, value, tb)

# Exception-Handler registrieren
sys.excepthook = global_exception_handler

if __name__ == '__main__':
    try:
        app = create_app()
        # Debug-Modus aktivieren
        app.config['DEBUG'] = True
        # Ausführliche Fehlerausgaben aktivieren
        app.config['PROPAGATE_EXCEPTIONS'] = True
        
        # Server starten
        app.run(host='0.0.0.0', port=7007, debug=True)
    except Exception as e:
        logging.error(f"Fehler beim Starten des Servers: {str(e)}")
        logging.error(traceback.format_exc())

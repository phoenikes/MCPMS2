"""
Logging-Konfiguration für den MS SQL Server API Server

Diese Datei enthält die zentrale Logging-Konfiguration für die Anwendung.
Alle Logs werden im Logging-Verzeichnis gespeichert.
"""
import os
import logging
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import datetime

# Logging-Verzeichnis
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logging")
os.makedirs(LOG_DIR, exist_ok=True)

# Log-Dateien
MAIN_LOG_FILE = os.path.join(LOG_DIR, "api_server.log")
DB_LOG_FILE = os.path.join(LOG_DIR, "database.log")
ACCESS_LOG_FILE = os.path.join(LOG_DIR, "access.log")
ERROR_LOG_FILE = os.path.join(LOG_DIR, "error.log")

# Formatierung
STANDARD_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)

DB_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - [DB] - %(message)s'
)

ACCESS_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s'
)

# Maximale Größe und Anzahl der Log-Dateien
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB
BACKUP_COUNT = 5

def setup_logging():
    """
    Richtet das Logging-System ein
    
    Erstellt verschiedene Logger für unterschiedliche Teile der Anwendung:
    - Hauptlogger für allgemeine Logs
    - Datenbanklogger für Datenbankoperationen
    - Zugriffslogger für API-Zugriffe
    - Fehlerlogger für Fehler
    """
    # Root-Logger konfigurieren
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Konsolen-Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(STANDARD_FORMAT)
    root_logger.addHandler(console_handler)
    
    # Haupt-Log-Datei
    main_file_handler = RotatingFileHandler(
        MAIN_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    main_file_handler.setFormatter(STANDARD_FORMAT)
    root_logger.addHandler(main_file_handler)
    
    # Datenbank-Logger
    db_logger = logging.getLogger('database')
    db_logger.setLevel(logging.DEBUG)
    db_logger.propagate = False  # Verhindert Duplizierung in Root-Logger
    
    db_file_handler = RotatingFileHandler(
        DB_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    db_file_handler.setFormatter(DB_FORMAT)
    db_logger.addHandler(db_file_handler)
    db_logger.addHandler(console_handler)  # Auch in Konsole ausgeben
    
    # Zugriffs-Logger
    access_logger = logging.getLogger('access')
    access_logger.setLevel(logging.INFO)
    access_logger.propagate = False
    
    access_file_handler = TimedRotatingFileHandler(
        ACCESS_LOG_FILE,
        when='midnight',
        interval=1,
        backupCount=30  # 30 Tage aufbewahren
    )
    access_file_handler.setFormatter(ACCESS_FORMAT)
    access_logger.addHandler(access_file_handler)
    
    # Fehler-Logger
    error_logger = logging.getLogger('error')
    error_logger.setLevel(logging.ERROR)
    error_logger.propagate = False
    
    error_file_handler = RotatingFileHandler(
        ERROR_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    error_file_handler.setFormatter(STANDARD_FORMAT)
    error_logger.addHandler(error_file_handler)
    error_logger.addHandler(console_handler)  # Auch in Konsole ausgeben
    
    logging.info("Logging-System initialisiert")
    return {
        'root': root_logger,
        'database': db_logger,
        'access': access_logger,
        'error': error_logger
    }

def log_database_connection(server, database, trusted_connection, username=None):
    """
    Protokolliert eine Datenbankverbindung
    
    Args:
        server: Name des Datenbankservers
        database: Name der Datenbank
        trusted_connection: Ob Windows-Authentifizierung verwendet wird
        username: Benutzername (nur bei SQL-Authentifizierung)
    """
    db_logger = logging.getLogger('database')
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    auth_type = "Windows-Authentifizierung" if trusted_connection else "SQL-Authentifizierung"
    user_info = "" if trusted_connection else f" mit Benutzer '{username}'"
    
    db_logger.info(f"=== DATENBANKVERBINDUNG HERGESTELLT ===")
    db_logger.info(f"Zeitstempel: {timestamp}")
    db_logger.info(f"Server: {server}")
    db_logger.info(f"Datenbank: {database}")
    db_logger.info(f"Authentifizierung: {auth_type}{user_info}")
    db_logger.info(f"======================================")
    
def log_database_error(error, operation=None):
    """
    Protokolliert einen Datenbankfehler
    
    Args:
        error: Fehlermeldung oder Exception
        operation: Optionale Beschreibung der Operation, die den Fehler verursacht hat
    """
    db_logger = logging.getLogger('database')
    error_logger = logging.getLogger('error')
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    operation_info = f" bei Operation '{operation}'" if operation else ""
    
    error_message = str(error)
    
    db_logger.error(f"=== DATENBANKFEHLER{operation_info} ===")
    db_logger.error(f"Zeitstempel: {timestamp}")
    db_logger.error(f"Fehler: {error_message}")
    db_logger.error(f"======================================")
    
    # Auch im allgemeinen Fehlerlog protokollieren
    error_logger.error(f"Datenbankfehler{operation_info}: {error_message}")

def log_api_access(request, response_status, duration_ms):
    """
    Protokolliert einen API-Zugriff
    
    Args:
        request: Flask-Request-Objekt
        response_status: HTTP-Statuscode
        duration_ms: Dauer der Anfrage in Millisekunden
    """
    access_logger = logging.getLogger('access')
    
    client_ip = request.remote_addr
    method = request.method
    path = request.path
    user_agent = request.headers.get('User-Agent', 'Unbekannt')
    
    access_logger.info(
        f"{client_ip} - {method} {path} - {response_status} - {duration_ms:.2f}ms - {user_agent}"
    )

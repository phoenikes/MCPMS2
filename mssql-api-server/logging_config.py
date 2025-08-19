"""
Logging-Konfiguration für den MS SQL Server API Server

Diese Datei enthält die zentrale Logging-Konfiguration für die Anwendung.
Alle Logs werden im Logging-Verzeichnis gespeichert.

Erweiterte Version mit detailliertem Logging für:
- Serververbindungen (IP, Port, Parameter)
- SQL-Abfragen (Typ, Tabellen, Ausführungszeit)
- API-Zugriffe (Request-Details, Response-Metriken)
- Fehler (Stack-Traces, Kontext)
"""
import os
import logging
import traceback
import socket
import json
import re
import time
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import datetime
from typing import Dict, Any, Optional, List, Tuple, Union

# Logging-Verzeichnis
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logging")
os.makedirs(LOG_DIR, exist_ok=True)

# Log-Dateien
MAIN_LOG_FILE = os.path.join(LOG_DIR, "api_server.log")
DB_LOG_FILE = os.path.join(LOG_DIR, "database.log")
ACCESS_LOG_FILE = os.path.join(LOG_DIR, "access.log")
ERROR_LOG_FILE = os.path.join(LOG_DIR, "error.log")
QUERY_LOG_FILE = os.path.join(LOG_DIR, "queries.log")
CONNECTION_LOG_FILE = os.path.join(LOG_DIR, "connections.log")
PERFORMANCE_LOG_FILE = os.path.join(LOG_DIR, "performance.log")

# Formatierung mit Request-ID und erweiterten Kontextinformationen
STANDARD_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(name)s - [%(request_id)s] - %(message)s'
)

# Farbige Formatierung für die Konsole
try:
    import colorama
    colorama.init()  # Initialisiert colorama für Windows-Unterstützung
    HAS_COLORAMA = True
except ImportError:
    HAS_COLORAMA = False

class ColoredFormatter(logging.Formatter):
    """Formatter-Klasse, die Fehlermeldungen rot und normale Meldungen weiß anzeigt"""
    # ANSI-Farbcodes
    COLORS = {
        'RESET': '\033[0m',
        'RED': '\033[31m',
        'GREEN': '\033[32m',
        'YELLOW': '\033[33m',
        'WHITE': '\033[37m'
    }
    
    LEVEL_COLORS = {
        logging.DEBUG: COLORS['WHITE'],
        logging.INFO: COLORS['WHITE'],
        logging.WARNING: COLORS['YELLOW'],
        logging.ERROR: COLORS['RED'],
        logging.CRITICAL: COLORS['RED']
    }
    
    def __init__(self, fmt=None, datefmt=None, style='%', use_colors=True):
        super().__init__(fmt, datefmt, style)
        # Prüfen, ob Farbcodes verwendet werden sollen
        # Auf Windows nur mit colorama oder wenn explizit aktiviert
        self.use_colors = use_colors and (os.name != 'nt' or HAS_COLORAMA)
    
    def format(self, record):
        # Standardformatierung anwenden
        formatted_message = super().format(record)
        
        # Farbcodierung basierend auf dem Log-Level hinzufügen, wenn aktiviert
        if self.use_colors:
            color = self.LEVEL_COLORS.get(record.levelno, self.COLORS['WHITE'])
            return f"{color}{formatted_message}{self.COLORS['RESET']}"
        else:
            return formatted_message


DB_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - [DB] - [%(request_id)s] - %(message)s'
)

ACCESS_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - [%(ip)s] - [%(request_id)s] - %(message)s'
)

QUERY_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - [DB:%(database)s] - [%(duration).2fms] - [%(request_id)s] - %(message)s'
)

CONNECTION_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - [SERVER:%(server)s] - [%(request_id)s] - %(message)s'
)

PERFORMANCE_FORMAT = logging.Formatter(
    '%(asctime)s - %(levelname)s - [%(operation)s] - %(duration).2fms - [%(request_id)s] - %(message)s'
)

# Filter zur Ergänzung fehlender Request-IDs
class RequestIdFilter(logging.Filter):
    """Filter, der fehlende Request-IDs durch 'no-request' ersetzt"""
    def filter(self, record):
        if not hasattr(record, 'request_id'):
            record.request_id = 'no-request'
        return True

# Maximale Größe und Anzahl der Log-Dateien
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB
BACKUP_COUNT = 5

# SQL-Abfragetypen für Klassifizierung
SELECT_PATTERN = re.compile(r'^\s*SELECT', re.IGNORECASE)
INSERT_PATTERN = re.compile(r'^\s*INSERT', re.IGNORECASE)
UPDATE_PATTERN = re.compile(r'^\s*UPDATE', re.IGNORECASE)
DELETE_PATTERN = re.compile(r'^\s*DELETE', re.IGNORECASE)
USE_DB_PATTERN = re.compile(r'^\s*USE\s+([\w\[\]]+)', re.IGNORECASE)
TABLE_NAME_PATTERN = re.compile(r'(?:FROM|INTO|UPDATE|JOIN)\s+([\w\.\[\]]+)', re.IGNORECASE)

# Hilfsfunktionen
def get_local_ip():
    """
    Ermittelt die lokale IP-Adresse des Clients
    
    Returns:
        str: Lokale IP-Adresse oder 'Unbekannt'
    """
    try:
        # Erstelle eine temporäre Socket-Verbindung, um die lokale IP zu ermitteln
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Verbinde zu einem externen Server (muss nicht erreichbar sein)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        try:
            # Alternative Methode, falls die erste fehlschlägt
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "Unbekannt"

def get_query_type(query):
    """
    Ermittelt den Typ einer SQL-Abfrage
    
    Args:
        query: SQL-Abfrage
        
    Returns:
        str: Abfragetyp (SELECT, INSERT, UPDATE, DELETE, USE, UNKNOWN)
    """
    query = query.strip()
    
    if SELECT_PATTERN.match(query):
        return "SELECT"
    elif INSERT_PATTERN.match(query):
        return "INSERT"
    elif UPDATE_PATTERN.match(query):
        return "UPDATE"
    elif DELETE_PATTERN.match(query):
        return "DELETE"
    elif USE_DB_PATTERN.match(query):
        return "USE"
    else:
        return "UNKNOWN"

def extract_table_names(query):
    """
    Extrahiert Tabellennamen aus einer SQL-Abfrage
    
    Args:
        query: SQL-Abfrage
        
    Returns:
        list: Liste der gefundenen Tabellennamen
    """
    matches = TABLE_NAME_PATTERN.findall(query)
    tables = []
    
    for match in matches:
        # Bereinige Tabellennamen von Klammern und Schema-Präfixen
        table = match.strip()
        if table.startswith('[') and table.endswith(']'):
            table = table[1:-1]
        
        # Entferne Schema-Präfixe
        if '.' in table:
            parts = table.split('.')
            table = parts[-1]
            if table.startswith('[') and table.endswith(']'):
                table = table[1:-1]
        
        tables.append(table)
    
    return tables

def setup_logging():
    """
    Richtet das erweiterte Logging-System ein
    
    Erstellt verschiedene Logger für unterschiedliche Teile der Anwendung:
    - Hauptlogger für allgemeine Logs
    - Datenbanklogger für Datenbankoperationen
    - Zugriffslogger für API-Zugriffe
    - Fehlerlogger für Fehler
    - Query-Logger für SQL-Abfragen mit Performance-Metriken
    - Connection-Logger für detaillierte Verbindungsinformationen
    - Performance-Logger für Leistungsüberwachung
    """
    # Root-Logger konfigurieren
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # RequestIdFilter erstellen
    request_id_filter = RequestIdFilter()
    
    # Konsolen-Handler mit farbiger Formatierung
    console_handler = logging.StreamHandler()
    colored_formatter = ColoredFormatter('%(asctime)s - %(levelname)s - %(name)s - [%(request_id)s] - %(message)s')
    console_handler.setFormatter(colored_formatter)
    console_handler.addFilter(request_id_filter)
    root_logger.addHandler(console_handler)
    
    # Haupt-Log-Datei
    main_file_handler = RotatingFileHandler(
        MAIN_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    main_file_handler.setFormatter(STANDARD_FORMAT)
    main_file_handler.addFilter(request_id_filter)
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
    db_file_handler.addFilter(request_id_filter)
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
    access_file_handler.addFilter(request_id_filter)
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
    error_file_handler.addFilter(request_id_filter)
    error_logger.addHandler(error_file_handler)
    error_logger.addHandler(console_handler)  # Auch in Konsole ausgeben
    
    # Query-Logger (neu)
    query_logger = logging.getLogger('query')
    query_logger.setLevel(logging.DEBUG)
    query_logger.propagate = False
    
    query_file_handler = RotatingFileHandler(
        QUERY_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    query_file_handler.setFormatter(QUERY_FORMAT)
    query_file_handler.addFilter(request_id_filter)
    query_logger.addHandler(query_file_handler)
    
    # Connection-Logger (neu)
    connection_logger = logging.getLogger('connection')
    connection_logger.setLevel(logging.INFO)
    connection_logger.propagate = False
    
    connection_file_handler = RotatingFileHandler(
        CONNECTION_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    connection_file_handler.setFormatter(CONNECTION_FORMAT)
    connection_file_handler.addFilter(request_id_filter)
    connection_logger.addHandler(connection_file_handler)
    connection_logger.addHandler(console_handler)  # Auch in Konsole ausgeben
    
    # Performance-Logger (neu)
    performance_logger = logging.getLogger('performance')
    performance_logger.setLevel(logging.INFO)
    performance_logger.propagate = False
    
    performance_file_handler = RotatingFileHandler(
        PERFORMANCE_LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT
    )
    performance_file_handler.setFormatter(PERFORMANCE_FORMAT)
    performance_file_handler.addFilter(request_id_filter)
    performance_logger.addHandler(performance_file_handler)
    
    logging.info("Erweitertes Logging-System initialisiert mit detaillierten Verbindungs- und Abfrageinformationen")
    return {
        'root': root_logger,
        'database': db_logger,
        'access': access_logger,
        'error': error_logger,
        'query': query_logger,
        'connection': connection_logger,
        'performance': performance_logger
    }

def log_sql_query(query, database=None, duration_ms=None, rows_affected=None, result_size=None):
    """
    Protokolliert eine SQL-Abfrage mit Performance-Metriken
    
    Args:
        query: SQL-Abfrage
        database: Name der Datenbank
        duration_ms: Ausführungszeit in Millisekunden
        rows_affected: Anzahl der betroffenen Zeilen
        result_size: Größe des Ergebnisses (Anzahl der Zeilen)
    """
    query_logger = logging.getLogger('query')
    perf_logger = logging.getLogger('performance')
    
    # Abfragetyp ermitteln
    query_type = get_query_type(query)
    
    # Tabellennamen extrahieren
    tables = extract_table_names(query)
    tables_str = ", ".join(tables) if tables else "Unbekannt"
    
    # Lange Abfragen kürzen für das Log
    max_query_length = 500
    log_query = query
    if len(query) > max_query_length:
        log_query = f"{query[:max_query_length]}..."
    
    # Performance-Metriken
    duration_str = f"{duration_ms:.2f}ms" if duration_ms is not None else "Unbekannt"
    rows_str = str(rows_affected) if rows_affected is not None else "Unbekannt"
    size_str = str(result_size) if result_size is not None else "Unbekannt"
    
    # Protokolliere die Abfrage im Query-Log
    extra_data = {
        'database': database or "Unbekannt",
        'duration': duration_ms or 0
    }
    
    query_logger.info(
        f"[{query_type}] {log_query}",
        extra=extra_data
    )
    
    query_logger.debug(
        f"Tabellen: {tables_str}, Dauer: {duration_str}, Zeilen: {rows_str}, Ergebnisgröße: {size_str}",
        extra=extra_data
    )
    
    # Performance-Metriken protokollieren
    if duration_ms is not None:
        operation = f"SQL-{query_type}"
        perf_logger.info(
            f"{operation} auf {tables_str}",
            extra={
                'operation': operation,
                'duration': duration_ms
            }
        )
        
        # Langsame Abfragen gesondert protokollieren
        if duration_ms > 1000:  # Mehr als 1 Sekunde
            perf_logger.warning(
                f"Langsame Abfrage: {query_type} auf {tables_str} ({duration_str})",
                extra={
                    'operation': operation,
                    'duration': duration_ms
                }
            )

def log_database_connection(server, database, trusted_connection, username=None, port=1433, connection_params=None):
    """
    Protokolliert eine Datenbankverbindung mit erweiterten Informationen
    
    Args:
        server: Name des Datenbankservers
        database: Name der Datenbank
        trusted_connection: Ob Windows-Authentifizierung verwendet wird
        username: Benutzername (nur bei SQL-Authentifizierung)
        port: Port des Datenbankservers (Standard: 1433)
        connection_params: Zusätzliche Verbindungsparameter
    """
    # Verwenden des neuen Connection-Loggers
    conn_logger = logging.getLogger('connection')
    db_logger = logging.getLogger('database')
    
    # Zeitstempel
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Authentifizierungsinformationen
    auth_type = "Windows-Authentifizierung" if trusted_connection else "SQL-Authentifizierung"
    user_info = "" if trusted_connection else f" mit Benutzer '{username}'"
    
    # Versuche, die IP-Adresse des Servers zu ermitteln
    server_ip = "Unbekannt"
    try:
        # Wenn der Server ein Hostname ist, versuche die IP-Adresse zu ermitteln
        if not re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', server):
            try:
                server_ip = socket.gethostbyname(server)
            except socket.gaierror:
                server_ip = "Nicht auflösbar"
        else:
            server_ip = server
    except Exception as e:
        server_ip = f"Fehler bei IP-Auflösung: {str(e)}"
    
    # Verbindungsparameter formatieren
    conn_params_str = "Keine"
    if connection_params:
        # Sensible Daten wie Passwörter maskieren
        masked_params = {k: '******' if k.lower() in ['password', 'pwd'] else v 
                        for k, v in connection_params.items()}
        conn_params_str = json.dumps(masked_params, ensure_ascii=False, indent=2)
    
    # Protokollieren mit beiden Loggern für Kompatibilität
    # Detaillierte Informationen im Connection-Logger
    conn_logger.info(f"=== NEUE DATENBANKVERBINDUNG ====", extra={'server': server})
    conn_logger.info(f"Zeitstempel: {timestamp}", extra={'server': server})
    conn_logger.info(f"Server: {server}", extra={'server': server})
    conn_logger.info(f"IP-Adresse: {server_ip}", extra={'server': server})
    conn_logger.info(f"Port: {port}", extra={'server': server})
    conn_logger.info(f"Datenbank: {database}", extra={'server': server})
    conn_logger.info(f"Authentifizierung: {auth_type}{user_info}", extra={'server': server})
    conn_logger.info(f"Client-Hostname: {socket.gethostname()}", extra={'server': server})
    conn_logger.info(f"Client-IP: {get_local_ip()}", extra={'server': server})
    conn_logger.info(f"Verbindungsparameter: \n{conn_params_str}", extra={'server': server})
    conn_logger.info(f"======================================", extra={'server': server})
    
    # Kompatibilität mit bestehendem Logging
    db_logger.info(f"=== DATENBANKVERBINDUNG HERGESTELLT ===")
    db_logger.info(f"Server: {server} ({server_ip}:{port})")
    db_logger.info(f"Datenbank: {database}")
    db_logger.info(f"Authentifizierung: {auth_type}{user_info}")
    db_logger.info(f"======================================")
    
def log_database_error(error, operation=None, query=None, database=None, context=None):
    """
    Protokolliert einen Datenbankfehler mit erweiterten Informationen
    
    Args:
        error: Fehlermeldung oder Exception
        operation: Optionale Beschreibung der Operation, die den Fehler verursacht hat
        query: SQL-Abfrage, die den Fehler verursacht hat
        database: Datenbank, in der der Fehler aufgetreten ist
        context: Zusätzliche Kontextinformationen
    """
    db_logger = logging.getLogger('database')
    error_logger = logging.getLogger('error')
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    operation_info = f" bei Operation '{operation}'" if operation else ""
    
    error_message = str(error)
    error_type = error.__class__.__name__ if isinstance(error, Exception) else "Fehler"
    
    # Stack-Trace erfassen
    stack_trace = ""
    if isinstance(error, Exception):
        stack_trace = traceback.format_exc()
    
    # Kontextinformationen formatieren
    context_str = ""
    if context:
        context_str = json.dumps(context, ensure_ascii=False, indent=2)
    
    # Detaillierte Fehlerprotokollierung
    db_logger.error(f"=== DATENBANKFEHLER{operation_info} ===")
    db_logger.error(f"Zeitstempel: {timestamp}")
    db_logger.error(f"Fehlertyp: {error_type}")
    db_logger.error(f"Fehlermeldung: {error_message}")
    
    if database:
        db_logger.error(f"Datenbank: {database}")
    
    if query:
        # Lange Abfragen kürzen
        max_query_length = 500
        if len(query) > max_query_length:
            db_logger.error(f"SQL-Abfrage (gekürzt): {query[:max_query_length]}...")
        else:
            db_logger.error(f"SQL-Abfrage: {query}")
    
    if context_str:
        db_logger.error(f"Kontext: \n{context_str}")
    
    if stack_trace:
        db_logger.error(f"Stack-Trace: \n{stack_trace}")
    
    db_logger.error(f"======================================")
    
    # Auch im allgemeinen Fehlerlog protokollieren mit mehr Details
    error_logger.error(f"Datenbankfehler{operation_info}: {error_message}", exc_info=True)
    
    # Wenn es sich um einen schwerwiegenden Fehler handelt, auch an die Konsole ausgeben
    if error_type in ["ConnectionError", "TimeoutError", "OperationalError"]:
        logging.critical(f"KRITISCHER DATENBANKFEHLER: {error_message}")

def log_api_access(request, response_status, duration_ms=None, response_size=None, user_id=None):
    """
    Protokolliert einen API-Zugriff mit erweiterten Informationen
    
    Args:
        request: Flask-Request-Objekt
        response_status: HTTP-Statuscode der Antwort
        duration_ms: Dauer der Anfrage in Millisekunden (optional)
        response_size: Größe der Antwort in Bytes (optional)
        user_id: ID des Benutzers, falls verfügbar (optional)
    """
    access_logger = logging.getLogger('access')
    performance_logger = logging.getLogger('performance')
    
    # IP-Adresse und Host des Clients
    ip = request.remote_addr
    host = request.host
    
    # Request-ID aus Flask g-Objekt oder Standardwert
    from flask import g
    request_id = getattr(g, 'request_id', 'no-request')
    
    # User-Agent extrahieren
    user_agent = request.headers.get('User-Agent', 'Unbekannt')
    
    # Referrer extrahieren
    referrer = request.headers.get('Referer', '-')
    query_string = request.query_string.decode('utf-8', errors='replace') if request.query_string else '-'
    content_type = request.headers.get('Content-Type', '-')
    content_length = request.headers.get('Content-Length', '-')
    host = request.headers.get('Host', '-')
    
    # Formatiere die Antwortgröße
    size_str = '-'
    if response_size is not None:
        if response_size < 1024:
            size_str = f"{response_size} B"
        elif response_size < 1024 * 1024:
            size_str = f"{response_size / 1024:.2f} KB"
        else:
            size_str = f"{response_size / (1024 * 1024):.2f} MB"
    
    # Protokolliere den Zugriff im Access-Log
    # Formatiere die Dauer korrekt
    duration_str = f"{duration_ms:.2f}" if duration_ms is not None else "0.00"
    
    access_logger.info(
        f"{request.method} {request.path} - {response_status} - {duration_str}ms - {size_str}",
        extra={
            'ip': ip,
            'request_id': request_id
        }
    )
    
    # Detaillierte Informationen im Access-Log
    access_logger.debug(
        f"Details: Host={host}, User-Agent={user_agent}, Referer={referrer}, "
        f"Query={query_string}, ContentType={content_type}, ContentLength={content_length}",
        extra={
            'ip': ip,
            'request_id': request_id
        }
    )
    
    # Protokolliere Performance-Metriken
    operation = f"{request.method} {request.path}"
    if duration_ms is not None:  # Nur protokollieren, wenn duration_ms vorhanden ist
        if response_status >= 400:
            # Bei Fehlern als Warnung protokollieren
            performance_logger.warning(
                f"API-Anfrage fehlgeschlagen: {operation} (Status {response_status})",
                extra={
                    'operation': operation,
                    'duration': duration_ms,
                    'request_id': request_id
                }
            )
        else:
            # Bei erfolgreichen Anfragen als Info protokollieren
            performance_logger.info(
                f"API-Anfrage: {operation}",
                extra={
                    'operation': operation,
                    'duration': duration_ms,
                    'request_id': request_id
                }
            )
        
        # Langsame Anfragen gesondert protokollieren
        if duration_ms > 1000:  # Mehr als 1 Sekunde
            performance_logger.warning(
                f"Langsame API-Anfrage: {operation} ({duration_ms:.2f}ms)",
                extra={
                    'operation': operation,
                    'duration': duration_ms,
                    'request_id': request_id
                }
            )

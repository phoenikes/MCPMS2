"""
Zentrale Konfigurationsdatei für den Zugriff auf den SQL Server.
"""
import os
import urllib.parse
from dotenv import load_dotenv

# Laden der Umgebungsvariablen
load_dotenv()

# SQL Server Konfiguration
SERVER_NAME = os.getenv("SQL_SERVER_NAME", "SQL-KI\\SQL_KI")
DATABASE_NAME = os.getenv("SQL_DATABASE_NAME", "SuPDatabase")
DRIVER_NAME = os.getenv("SQL_DRIVER_NAME", "ODBC Driver 17 for SQL Server")

# Authentifizierung
SQL_TRUSTED_CONNECTION = os.getenv("SQL_TRUSTED_CONNECTION", "True").lower() == "true"
SQL_USERNAME = os.getenv("SQL_USERNAME", "sa")
SQL_PASSWORD = os.getenv("SQL_PASSWORD", "Rr@mD25MuS$PcDoT")

# Flask Konfiguration
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("FLASK_PORT", "7007"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

def get_connection_string(trusted_connection=None, username=None, password=None):
    """
    Generiert einen SQLAlchemy 2.0-Verbindungsstring für den SQL Server.
    
    Args:
        trusted_connection (bool, optional): Windows-Authentifizierung verwenden
        username (str, optional): Benutzername für SQL-Authentifizierung
        password (str, optional): Passwort für SQL-Authentifizierung
        
    Returns:
        str: SQLAlchemy-Verbindungsstring
    """
    # Standard-Werte verwenden, falls nicht angegeben
    if trusted_connection is None:
        trusted_connection = SQL_TRUSTED_CONNECTION
    if username is None:
        username = SQL_USERNAME
    if password is None:
        password = SQL_PASSWORD
    
    if trusted_connection:
        params = urllib.parse.quote_plus(
            f"DRIVER={{{DRIVER_NAME}}};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};Trusted_Connection=yes;TrustServerCertificate=yes"
        )
    else:
        params = urllib.parse.quote_plus(
            f"DRIVER={{{DRIVER_NAME}}};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};UID={username};PWD={password};TrustServerCertificate=yes"
        )
    
    return f"mssql+pyodbc:///?odbc_connect={params}"

def get_pyodbc_connection_string(trusted_connection=None, username=None, password=None):
    """
    Generiert einen direkten pyodbc-Verbindungsstring für den SQL Server.
    
    Args:
        trusted_connection (bool, optional): Windows-Authentifizierung verwenden
        username (str, optional): Benutzername für SQL-Authentifizierung
        password (str, optional): Passwort für SQL-Authentifizierung
        
    Returns:
        str: Direkter pyodbc-Verbindungsstring
    """
    if trusted_connection is None:
        trusted_connection = SQL_TRUSTED_CONNECTION
    if username is None:
        username = SQL_USERNAME  
    if password is None:
        password = SQL_PASSWORD
        
    if trusted_connection:
        return f"DRIVER={{{DRIVER_NAME}}};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};Trusted_Connection=yes;TrustServerCertificate=yes;"
    else:
        return f"DRIVER={{{DRIVER_NAME}}};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};UID={username};PWD={password};TrustServerCertificate=yes;"

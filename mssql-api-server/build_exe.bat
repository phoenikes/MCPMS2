@echo off
REM =====================================================================
REM MS SQL Server API - EXE Build-Skript
REM =====================================================================
REM Dieses Skript erstellt eine eigenständige EXE-Datei für den MS SQL Server API-Server
REM Autor: Markus
REM Datum: 28.07.2025
REM =====================================================================

echo MS SQL Server API - EXE Build-Skript
echo =====================================================================
echo.

REM Setze Umgebungsvariablen
set PYTHONOPTIMIZE=1
set PYTHONDONTWRITEBYTECODE=1

REM Prüfe, ob Python installiert ist
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo FEHLER: Python ist nicht installiert oder nicht im PATH verfügbar.
    echo Bitte installieren Sie Python 3.8 oder höher.
    exit /b 1
)

REM Prüfe, ob PyInstaller installiert ist
pip show pyinstaller >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo PyInstaller nicht gefunden. Installation wird durchgeführt...
    pip install pyinstaller
    if %ERRORLEVEL% NEQ 0 (
        echo FEHLER: PyInstaller konnte nicht installiert werden.
        exit /b 1
    )
)

echo Überprüfe Abhängigkeiten...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo WARNUNG: Einige Abhängigkeiten konnten nicht installiert werden.
    echo Der Build wird fortgesetzt, könnte aber fehlschlagen.
)

echo.
echo Erstelle Verzeichnisse...
if not exist "dist" mkdir dist
if not exist "build" mkdir build
if not exist "logs" mkdir logs

echo.
echo Erstelle EXE mit PyInstaller...
pyinstaller --clean -y mssql_api_server.spec

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo FEHLER: Der Build-Prozess ist fehlgeschlagen.
    exit /b 1
)

echo.
echo Kopiere zusätzliche Dateien...
if not exist "dist\apimsdata\logging" mkdir "dist\apimsdata\logging"
copy /Y "logging_config.py" "dist\apimsdata\"
if exist ".env" copy /Y ".env" "dist\apimsdata\"
if exist ".env.example" copy /Y ".env.example" "dist\apimsdata\"

echo.
echo Erstelle Startskript...
echo @echo off > "dist\apimsdata\start_api_server.bat"
echo echo MS SQL Server API Server wird gestartet... >> "dist\apimsdata\start_api_server.bat"
echo echo Drücken Sie STRG+C, um den Server zu beenden. >> "dist\apimsdata\start_api_server.bat"
echo. >> "dist\apimsdata\start_api_server.bat"
echo apimsdata.exe >> "dist\apimsdata\start_api_server.bat"

echo.
echo Build abgeschlossen. Die ausführbare Datei befindet sich im Verzeichnis 'dist\apimsdata'.
echo.
echo Führen Sie 'dist\apimsdata\start_api_server.bat' aus, um den Server zu starten.
echo.

exit /b 0

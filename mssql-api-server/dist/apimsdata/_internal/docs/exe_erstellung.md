# Anleitung zur Erstellung einer ausführbaren Datei (EXE) für den MSSQL API Server

Diese Dokumentation beschreibt den Prozess zur Erstellung einer eigenständigen ausführbaren Datei (EXE) für den MSSQL API Server. Die EXE-Datei ermöglicht die Ausführung des API-Servers ohne installierte Python-Umgebung auf dem Zielsystem.

## Voraussetzungen

Folgende Komponenten müssen installiert sein:

1. Python 3.x (vorzugsweise Python 3.9 oder höher)
2. Pip (Python-Paketmanager)
3. Alle Abhängigkeiten aus der `requirements.txt`
4. PyInstaller (wird zur Erstellung der EXE verwendet)

## Installationsschritte für die Voraussetzungen

```powershell
# Installation von PyInstaller
pip install pyinstaller

# Installation der Projektabhängigkeiten
pip install -r requirements.txt

# Installation von Pillow für die Icon-Erstellung (falls nicht vorhanden)
pip install pillow
```

## Erstellung des Icons (optional)

Das Projekt enthält ein Skript zur Erstellung eines einfachen API-Icons. Dieses kann wie folgt ausgeführt werden:

```powershell
python docs/api_icon.py
```

Dies erstellt die Datei `docs/api_icon.ico`, die als Icon für die ausführbare Datei verwendet wird.

## Die Spec-Datei

Die Spec-Datei (`apimsdata.spec`) ist das Herzstück des Build-Prozesses. Sie definiert, wie PyInstaller die ausführbare Datei erstellen soll. Die wichtigsten Konfigurationsparameter sind:

- **Hauptskript**: `app.py` (Einstiegspunkt der Anwendung)
- **Eingebundene Dateien**: Konfigurationsdateien, Dokumentation, etc.
- **Versteckte Importe**: Module, die PyInstaller nicht automatisch erkennt
- **Icon**: Das zu verwendende Anwendungssymbol

Die Spec-Datei ist bereits im Projekt enthalten und muss normalerweise nicht angepasst werden.

## Build-Prozess

Um die ausführbare Datei zu erstellen, führen Sie folgenden Befehl im Hauptverzeichnis des Projekts aus:

```powershell
pyinstaller apimsdata.spec
```

Der Build-Prozess durchläuft folgende Schritte:

1. Analyse der Abhängigkeiten
2. Erstellung eines komprimierten Python-Archivs (PYZ)
3. Kompilierung der ausführbaren Datei
4. Sammlung aller benötigten Dateien im Ausgabeverzeichnis

Nach Abschluss des Prozesses finden Sie die ausführbare Datei und alle benötigten Dateien im Verzeichnis `dist/apimsdata/`.

## Ausgabeverzeichnis

Die erstellte ausführbare Datei und alle zugehörigen Dateien befinden sich im Verzeichnis:

```
dist/apimsdata/
```

Dieses Verzeichnis enthält:

- `apimsdata.exe`: Die Hauptanwendung
- Python-Bibliotheken und -Module
- Alle in der Spec-Datei angegebenen zusätzlichen Dateien

## Verteilung der Anwendung

Um die Anwendung zu verteilen, kopieren Sie den gesamten Inhalt des Verzeichnisses `dist/apimsdata/` auf das Zielsystem. Die Anwendung kann dann durch Ausführen von `apimsdata.exe` gestartet werden.

**Wichtig**: Stellen Sie sicher, dass die `.env`-Datei korrekt konfiguriert ist, insbesondere die Datenbankverbindungsparameter.

## Bekannte Probleme und Lösungen

### 1. Fehlende DLLs

Wenn beim Start der Anwendung Fehler bezüglich fehlender DLLs auftreten, installieren Sie das Visual C++ Redistributable Package:
- [Microsoft Visual C++ Redistributable](https://support.microsoft.com/de-de/help/2977003/the-latest-supported-visual-c-downloads)

### 2. Datenbankverbindungsprobleme

Stellen Sie sicher, dass auf dem Zielsystem die entsprechenden Datenbanktreiber installiert sind:
- [Microsoft ODBC Driver für SQL Server](https://docs.microsoft.com/de-de/sql/connect/odbc/download-odbc-driver-for-sql-server)

### 3. Fehlende Module

Wenn bestimmte Module nicht gefunden werden, überprüfen Sie die `hiddenimports`-Liste in der Spec-Datei und fügen Sie fehlende Module hinzu.

## Anpassung der Spec-Datei

Falls Sie die Spec-Datei anpassen müssen (z.B. um weitere Dateien einzubinden oder Module hinzuzufügen), bearbeiten Sie die Datei `apimsdata.spec` und ändern Sie die entsprechenden Parameter:

```python
# Beispiel: Hinzufügen weiterer Dateien
datas=[
    # Bestehende Einträge...
    ('neue_datei.txt', '.'),  # Neue Datei hinzufügen
],

# Beispiel: Hinzufügen weiterer versteckter Importe
hiddenimports=[
    # Bestehende Einträge...
    'neues_modul',  # Neues Modul hinzufügen
],
```

## Versionierung

Bei jeder neuen Version des Projekts sollte eine neue EXE erstellt werden. Empfohlene Vorgehensweise:

1. Aktualisieren Sie die Versionsnummer in der README.md und anderen relevanten Dateien
2. Erstellen Sie einen Git-Tag für die neue Version
3. Erstellen Sie die neue EXE mit PyInstaller
4. Testen Sie die EXE gründlich
5. Verteilen Sie die neue Version

## Automatisierung des Build-Prozesses

Um den Build-Prozess zu automatisieren, können Sie ein einfaches Build-Skript erstellen:

```python
# build_exe.py
import os
import subprocess
import shutil

# Erstelle Icon
print("Erstelle Icon...")
subprocess.run(["python", "docs/api_icon.py"], check=True)

# Erstelle EXE
print("Erstelle EXE...")
subprocess.run(["pyinstaller", "apimsdata.spec"], check=True)

print("Build abgeschlossen. Die EXE befindet sich im Verzeichnis 'dist/apimsdata/'")
```

Dieses Skript kann dann einfach mit `python build_exe.py` ausgeführt werden.

## Zusammenfassung

Die Erstellung einer EXE für den MSSQL API Server umfasst folgende Schritte:

1. Installation der erforderlichen Pakete (PyInstaller, Projektabhängigkeiten)
2. Optional: Erstellung eines Icons
3. Ausführung von PyInstaller mit der vorhandenen Spec-Datei
4. Verteilung des Inhalts des Ausgabeverzeichnisses

Durch Befolgen dieser Anleitung können Sie jederzeit eine neue Version der ausführbaren Datei erstellen, die auf Systemen ohne installierte Python-Umgebung ausgeführt werden kann.

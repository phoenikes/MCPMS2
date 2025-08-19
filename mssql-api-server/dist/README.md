# MSSQL API Server - Ausführbare Anwendung

## Übersicht

Diese ausführbare Datei enthält den MSSQL API Server, der eine REST-API für die Kommunikation mit Microsoft SQL Server Datenbanken bereitstellt. Die Anwendung wurde mit PyInstaller in eine eigenständige EXE-Datei kompiliert und benötigt keine separate Python-Installation.

## Verwendung

1. **Starten des Servers**:
   - Doppelklicken Sie auf `apimsdata.exe`
   - Alternativ können Sie die Anwendung über die Kommandozeile starten:
     ```
     apimsdata.exe
     ```

2. **Konfiguration**:
   - Die Konfigurationsdatei `config.ini` muss im selben Verzeichnis wie die EXE-Datei liegen
   - Stellen Sie sicher, dass die Datenbankverbindungsinformationen korrekt sind

3. **Zugriff auf die API**:
   - Der Server läuft standardmäßig auf `http://localhost:7007`
   - Die API-Dokumentation ist unter `http://localhost:7007/docs` verfügbar

## API-Endpunkte

Die wichtigsten API-Endpunkte sind:

- `/api/execute_sql` - SQL-Abfragen ausführen
- `/api/schema/tables` - Tabellenliste abrufen
- `/api/schema/analyze` - Datenbankschema analysieren
- `/api/upsert_data` - Datensätze einfügen oder aktualisieren
- `/api/check_upsert_data` - Überprüfen, ob ein Datensatz existiert

## Fehlerbehebung

Falls Probleme auftreten:

1. Stellen Sie sicher, dass der SQL Server läuft und erreichbar ist
2. Überprüfen Sie die Konfigurationsdatei auf korrekte Verbindungsinformationen
3. Prüfen Sie, ob der Port 7007 verfügbar ist und nicht von einer anderen Anwendung verwendet wird
4. Bei Fehlern überprüfen Sie die Logdatei im Verzeichnis der Anwendung

## Erstellt am

29.07.2025

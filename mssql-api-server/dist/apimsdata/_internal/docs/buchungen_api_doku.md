## Buchungen-API

Die Buchungen-API ermöglicht das Abrufen und Verwalten von Buchungen in der Datenbank.

### GET /api/buchungen

**Beschreibung:** Ruft Buchungen aus der Datenbank ab. Ohne Parameter werden alle Buchungen zurückgegeben. Mit Parametern kann nach bestimmten Buchungen gefiltert werden.

**Parameter:**
- `factorial_id` (optional): Filtert Buchungen nach der factorial_id
- `art_rechnung` (optional): Filtert Buchungen nach der ArtRechnung

**Beispielaufruf:**
```python
def get_buchungen(factorial_id=None, art_rechnung=None):
    url = f"{BASE_URL}/api/buchungen"
    params = {}
    if factorial_id:
        params["factorial_id"] = factorial_id
    if art_rechnung:
        params["art_rechnung"] = art_rechnung
    response = requests.get(url, params=params)
    return response.json()
```

**Rückgabewerte:**
```json
{
  "success": true,
  "buchungen": [
    {
      "ID": 1,
      "factorial_id": 6509,
      "ArtRechnung": 1100,
      "Betrag": 1500.00,
      "Datumvon": "2024-01-01",
      "Datumbis": "2024-01-31",
      "Bemerkung": "Privatabrechnung 1/2024",
      "Rechnungsnummer": "2001-Sandrock-1-2024-1100",
      "Saldo": "P",
      "Erstellt": "2024-07-30T10:15:30",
      "Geaendert": "2024-07-30T10:15:30"
    }
  ],
  "count": 1
}
```

### POST /api/buchungen/upsert

**Beschreibung:** Erstellt eine neue Buchung oder aktualisiert eine bestehende Buchung in der Datenbank. Die Methode erkennt automatisch, ob es sich um ein Update oder Insert handelt, basierend auf der übergebenen ID.

**Parameter:**
JSON-Objekt mit folgenden Feldern:
- `ID` (optional): Bei vorhandener ID wird die Buchung aktualisiert, sonst neu erstellt
- `factorial_id` (erforderlich): Die factorial_id als Integer
- `ArtRechnung` (erforderlich): Die Art der Rechnung (z.B. 1100, 9500, 9530)
- `Betrag` (erforderlich): Der Betrag der Buchung als Dezimalzahl
- `Datumvon` (optional): Startdatum im Format "YYYY-MM-DD"
- `Datumbis` (optional): Enddatum im Format "YYYY-MM-DD"
- `Bemerkung` (optional): Wird automatisch generiert, wenn nicht angegeben
- `Rechnungsnummer` (optional): Wird automatisch generiert, wenn nicht angegeben
- `Saldo` (optional): Wird automatisch basierend auf ArtRechnung gesetzt

**Beispielaufruf:**
```python
def upsert_buchung(data):
    url = f"{BASE_URL}/api/buchungen/upsert"
    response = requests.post(url, json=data)
    return response.json()

# Beispiel für eine neue Buchung
buchung_data = {
    "factorial_id": 6509,
    "ArtRechnung": 1100,
    "Betrag": 1500.00,
    "Datumvon": "2024-01-01",
    "Datumbis": "2024-01-31"
}
result = upsert_buchung(buchung_data)
```

**Rückgabewerte bei Erfolg:**
```json
{
  "success": true,
  "message": "Buchung erfolgreich erstellt",
  "buchung": {
    "ID": 1,
    "factorial_id": 6509,
    "ArtRechnung": 1100,
    "Betrag": 1500.00,
    "Datumvon": "2024-01-01",
    "Datumbis": "2024-01-31",
    "Bemerkung": "Privatabrechnung 1/2024",
    "Rechnungsnummer": "2001-Sandrock-1-2024-1100",
    "Saldo": "P",
    "Erstellt": "2024-07-30T10:15:30",
    "Geaendert": "2024-07-30T10:15:30"
  }
}
```

**Rückgabewerte bei Fehler:**
```json
{
  "success": false,
  "error": "Pflichtfeld 'Betrag' fehlt"
}
```

**Hinweise zur automatischen Generierung:**

**Bemerkung:**
Die Bemerkung wird automatisch basierend auf der ArtRechnung generiert:
- 9500, 9501, 9002: "Monatsabrechnung M/JJJJ"
- 9530: "Katheterinterventionsverguetung M/JJJJ"
- 9531: "Kathetermaterialmonatsabrechnung M/JJJJ"
- 9101: "Verwaltung {Monatsname}"
- 9102: "LSI {Monatsname}"
- 1100: "Privatabrechnung M/JJJJ"

**Rechnungsnummer:**
Die Rechnungsnummer wird automatisch basierend auf der ArtRechnung generiert:
- 9530, 9531, 1100: "{Nummer}-{PersonenName}-{M}-{JJJJ}-{ArtRechnung}"
- 9500, 9501, 9002: "{Nummer}-{PersonenName}-{M}-{JJJJ}"
- 9101, 9102: "{MM}-{JJJJ}"

**Saldo:**
Der Saldo wird automatisch basierend auf der ArtRechnung gesetzt:
- 9500, 9530, 1100: "P"
- 9501, 9531, 9101, 9102: "M"
- 9002: "0"

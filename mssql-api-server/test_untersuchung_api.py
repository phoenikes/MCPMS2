import requests
import json
import sys

# Test der GET-Anfrage mit Datum-Filter
print("Test der GET-Anfrage mit Datum-Filter...")
response = requests.get('http://localhost:7007/api/untersuchung?datum=31.07.2025')
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Anzahl Datensätze: {len(data.get('data', []))}")
    print(f"Erster Datensatz: {json.dumps(data.get('data', [])[0], indent=2, ensure_ascii=False) if data.get('data') else 'Keine Daten'}")
else:
    print(f"Fehler: {response.text}")

# Test der Upsert-Funktion
print("\nTest der Upsert-Funktion...")
upsert_data = {
    "Datum": "31.07.2025",
    "HerzkatheterID": 1,
    "PatientID": 12345,
    "UntersucherAbrechnungID": 1,
    "UntersuchungartID": 1
}
upsert_response = requests.post('http://localhost:7007/api/untersuchung/upsert', json=upsert_data)
print(f"Status: {upsert_response.status_code}")
print(f"Antwort: {json.dumps(upsert_response.json(), indent=2, ensure_ascii=False) if upsert_response.status_code == 200 else upsert_response.text}")

# Test der GET-Anfrage mit PatientID-Filter
print("\nTest der GET-Anfrage mit PatientID-Filter...")
response = requests.get('http://localhost:7007/api/untersuchung?patientID=12345')
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Anzahl Datensätze: {len(data.get('data', []))}")
    print(f"Erster Datensatz: {json.dumps(data.get('data', [])[0], indent=2, ensure_ascii=False) if data.get('data') else 'Keine Daten'}")
else:
    print(f"Fehler: {response.text}")

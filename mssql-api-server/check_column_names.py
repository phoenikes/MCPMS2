"""
Skript zum Überprüfen der Spaltennamen in der Untersuchung-Tabelle.
"""
import pyodbc

def get_connection():
    """Stellt eine direkte Verbindung zur SQLHK-Datenbank her"""
    conn_str = (
        "Driver={ODBC Driver 17 for SQL Server};"
        "Server=SQL-KI\\SQL_KI;"
        "Database=SQLHK;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

def check_table_columns(table_name):
    """Überprüft die Spaltennamen einer Tabelle"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # SQL-Abfrage für Spaltennamen
    sql = f"""
    SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = '{table_name}'
    ORDER BY ORDINAL_POSITION
    """
    
    cursor.execute(sql)
    columns = cursor.fetchall()
    
    print(f"Spalten in der Tabelle '{table_name}':")
    for column in columns:
        col_name = column[0]
        data_type = column[1]
        max_length = column[2] if column[2] is not None else 'N/A'
        print(f"  - {col_name} ({data_type}, max length: {max_length})")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    check_table_columns("Untersuchung")

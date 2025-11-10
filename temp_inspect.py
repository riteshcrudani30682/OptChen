import sqlite3
import pandas as pd

db_path = r'd:\NSE_OptionChain\trading_history.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

if tables:
    print("Tables in the database:")
    for table in tables:
        table_name = table[0]
        print(f"--- Table: {table_name} ---")
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 5", conn)
            if not df.empty:
                print(df.to_string())
            else:
                print("Table is empty.")
        except Exception as e:
            print(f"Could not read table {table_name}: {e}")
        print("\n")
else:
    print("No tables found in the database.")

conn.close()

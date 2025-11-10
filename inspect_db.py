import sqlite3
import os

db_path = 'd:\\NSE_OptionChain\\trading_history.db'

if not os.path.exists(db_path):
    print(f"Error: Database file not found at {db_path}")
else:
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        if not tables:
            print("No tables found in the database.")
        else:
            print("Tables found in the database:")
            for table_name in tables:
                table_name = table_name[0]
                print(f"\n--- Table: {table_name} ---")

                # Get table schema
                cursor.execute(f"PRAGMA table_info({table_name});")
                columns = cursor.fetchall()
                print("Schema:")
                for col in columns:
                    print(f"  {col[1]} ({col[2]})")

                # Get first 5 rows of data
                print("\nSample Data (first 5 rows):")
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 5;")
                rows = cursor.fetchall()
                if not rows:
                    print("  No data in this table.")
                else:
                    for row in rows:
                        print(f"  {row}")

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        if conn:
            conn.close()
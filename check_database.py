
import sqlite3
from pathlib import Path

db_path = Path("instance") / "pcos_twin.db"

connection = sqlite3.connect(db_path)

query = """
SELECT name
FROM sqlite_master
WHERE type = ?
ORDER BY name;
"""

tables = connection.execute(query, ("table",)).fetchall()

print("\nDATABASE TABLES")
print("----------------")

for table in tables:
    print(table[0])

connection.close()
import csv
import sqlite3

import generate_data   # creates the fake data
import build_profiles  # cleans, matches, scores and checks it

db = sqlite3.connect(":memory:")
rows = build_profiles.buyers
cols = list(rows[0])
types = {c: "INTEGER" if isinstance(rows[0][c], int) else "TEXT" for c in cols}
db.execute("CREATE TABLE buyers (" + ", ".join(f"{c} {types[c]}" for c in cols) + ")")
db.executemany(f"INSERT INTO buyers VALUES ({','.join('?' * len(cols))})",
               [list(r.values()) for r in rows])

for query in open("queries.sql").read().split(";"):
    if query.strip():
        result = db.execute(query)
        print("\n" + query.strip().splitlines()[0])
        print([d[0] for d in result.description])
        for row in result.fetchall()[:5]:
            print(row)

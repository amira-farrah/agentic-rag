import sqlite3
from create_db import DB_FILE
MAX_ROWS = 20  # not too much text for the llm
def connect():
    # mode=ro : sqlite itself refuses any write
    return sqlite3.connect(f"file:{DB_FILE}?mode=ro", uri=True)
def get_schema():
    # the CREATE TABLE lines, the llm needs them to write the query
    con = connect()
    rows = con.execute("SELECT sql FROM sqlite_master WHERE type = 'table'").fetchall()
    con.close()
    return "\n".join(r[0] for r in rows)
def run_sql(query):
    # only SELECT is accepted
    if not query.strip().lower().startswith("select"):
        return {"status": "error", "query": query, "error": "Only SELECT queries are allowed."}
    con = connect()
    try:
        cursor = con.execute(query)
        columns = [c[0] for c in cursor.description]  # names of the columns
        # one more row than the limit, to know if the result was cut
        rows = [dict(zip(columns, r)) for r in cursor.fetchmany(MAX_ROWS + 1)]
        # SUM with no data gives one row with None, so I look if there is a real value
        found = any(value is not None for row in rows for value in row.values())
        return {"status": "ok" if found else "empty", "query": query, "rows": rows[:MAX_ROWS], "cut": len(rows) > MAX_ROWS}
    except sqlite3.Error as e:
        # the message goes back to the llm so it can correct the query
        return {"status": "error", "query": query, "error": str(e)}
    finally:  # always close, even after an error
        con.close()
if __name__ == "__main__":
    print(get_schema())
    tests = [  # filter, 2 joins + sum, empty, wrong column, delete, 2 queries in 1
        "SELECT name, region, palms FROM parcels WHERE region = 'Tozeur'",
        "SELECT v.name, SUM(o.quantity_kg) AS total_kg FROM operations o JOIN parcels p ON o.parcel_id = p.id JOIN varieties v ON p.variety_id = v.id WHERE o.type = 'harvest' AND o.op_date LIKE '2025%' GROUP BY v.name ORDER BY total_kg DESC",
        "SELECT * FROM parcels WHERE region = 'Sfax'",
        "SELECT SUM(o.quantity_kg) AS total_kg FROM operations o JOIN parcels p ON o.parcel_id = p.id WHERE p.region = 'Sfax'",
        "SELECT price FROM varieties",
        "DELETE FROM operations",
        "SELECT 1; DELETE FROM operations",
    ]
    for q in tests:
        print("\nquery :", q)
        print("result :", run_sql(q))
    # try to write without my SELECT check, to see if sqlite blocks it alone
    con = connect()
    try:
        con.execute("DELETE FROM operations")
    except sqlite3.Error as e:
        print("\nwrite test :", e)
    con.close()
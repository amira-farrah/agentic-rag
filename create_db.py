import random
import sqlite3
DB_FILE = "farm.db"  # the database is just one file
VARIETIES = [(1, "Deglet Nour", 6.5), (2, "Allig", 4.0), (3, "Khouat Allig", 3.5), (4, "Kenta", 3.0)]  # id, name, price of 1 kg
# id, name, region, number of palms, year planted, variety
PARCELS = [
    (1, "Oasis Nord", "Tozeur", 120, 1998, 1),
    (2, "Oasis Sud", "Tozeur", 80, 2005, 2),
    (3, "El Faouar", "Kebili", 150, 2001, 1),
    (4, "Douz Est", "Kebili", 60, 2015, 4),
    (5, "Douz Ouest", "Kebili", 90, 2010, 3),
    (6, "Chenini", "Gabes", 40, 1995, 4),
    (7, "El Guettar", "Gafsa", 70, 2012, 1),
    (8, "Nefta", "Tozeur", 100, 2008, 2),
]
def make_operations():
    random.seed(1)  # same data every time I run the script
    operations = []
    for year in [2025, 2026]:  # 2 seasons
        for parcel_id, name, region, palms, planted_year, variety_id in PARCELS:
            operations.append((parcel_id, f"{year}-04-{random.randint(1, 20):02d}", "pollination", None, palms * 4))  # 4 dinars per palm
            operations.append((parcel_id, f"{year}-05-{random.randint(1, 28):02d}", "fertilization", palms * 2, palms * 3))  # 2 kg and 3 dinars per palm
            # 2 parcels got no treatment in 2026
            if not (year == 2026 and parcel_id in (4, 6)):
                operations.append((parcel_id, f"{year}-07-{random.randint(1, 28):02d}", "treatment", None, palms * random.randint(3, 8)))
            # an old palm gives more dates than a young one
            kg_per_palm = random.randint(45, 65) if planted_year < 2006 else random.randint(25, 45)
            operations.append((parcel_id, f"{year}-10-{random.randint(5, 30):02d}", "harvest", palms * kg_per_palm, palms * 5))  # total kg of the parcel
    return operations
def create_db():
    con = sqlite3.connect(DB_FILE)
    con.execute("PRAGMA foreign_keys = ON")  # sqlite doesn't check the foreign keys without this
    with open("schema.sql", encoding="utf-8") as f:
        con.executescript(f.read())  # creates the 3 tables
    con.executemany("INSERT INTO varieties VALUES (?, ?, ?)", VARIETIES)  # each ? takes one value
    con.executemany("INSERT INTO parcels VALUES (?, ?, ?, ?, ?, ?)", PARCELS)
    con.executemany("INSERT INTO operations (parcel_id, op_date, type, quantity_kg, cost_dt) VALUES (?, ?, ?, ?, ?)", make_operations())
    con.commit()  # save
    for table in ["varieties", "parcels", "operations"]:
        print(table, ":", con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], "rows")
    print("broken foreign keys :", con.execute("PRAGMA foreign_key_check").fetchall())  # empty list = all links are good
    con.close()
if __name__ == "__main__":
    create_db()
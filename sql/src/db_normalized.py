import sqlite3
import pandas as pd

conn = sqlite3.connect("data/processed/marinefish.db")
df = pd.read_parquet("data/processed/clean.parquet")

# Очищаем старую таблицу
conn.execute("DROP TABLE IF EXISTS marinefish")

# Создаем таблицы (выполняем наш DDL)
with open("sql/schema_sqlite.sql", "r", encoding="utf-8") as f:
    conn.executescript(f.read())

# Заполняем справочники
families = df["family"].dropna().unique()
for fam in families:
    conn.execute("INSERT OR IGNORE INTO families (family_name) VALUES (?)", (fam,))

genera = df["genus"].dropna().unique()
for gen in genera:
    conn.execute("INSERT OR IGNORE INTO genera (genus_name) VALUES (?)", (gen,))

# Получаем ID для связи
fam_dict = (
    pd.read_sql("SELECT * FROM families", conn).set_index("family_name")["id"].to_dict()
)
gen_dict = (
    pd.read_sql("SELECT * FROM genera", conn).set_index("genus_name")["id"].to_dict()
)

# Заполняем основную таблицу
for _, row in df.iterrows():
    conn.execute(
        "INSERT INTO fish_species (sci_name, family_id, genus_id, shape_area) VALUES (?, ?, ?, ?)",
        (
            row["sci_name"],
            fam_dict.get(row["family"]),
            gen_dict.get(row["genus"]),
            row.get("shape_area"),
        ),
    )

conn.commit()
print("Нормализованная база данных успешно создана и заполнена!")
conn.close()

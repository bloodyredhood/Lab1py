import sqlite3
import pandas as pd


def load_to_sqlite(parquet_path, db_path):
    # Читаем очищенные данные
    df = pd.read_parquet(parquet_path)

    # Подключаемся к базе (она создастся автоматически)
    conn = sqlite3.connect(db_path)

    # Загружаем данные в таблицу 'marinefish'
    df.to_sql("marinefish", conn, if_exists="replace", index=False)

    # Проверяем, что загрузилось
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM marinefish")
    count = cursor.fetchone()[0]

    print(f"Успешно загружено {count} строк в SQLite ({db_path})")
    conn.close()


if __name__ == "__main__":
    load_to_sqlite("data/processed/clean.parquet", "data/processed/marinefish.db")

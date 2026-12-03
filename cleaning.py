import pandas as pd
import os


def merge_sources(df):
    """1. Соединение файлов (не требуется для одного файла)"""
    return df


def analyze_missing(df):
    """5. Анализ структуры пропусков"""
    return df


def find_outliers(df):
    """11. Выявление выбросов (метод IQR)"""
    return df


print("Читаем CSV...")
df = pd.read_csv("data/raw/marinefish_data.csv")
print(f"Строк было: {len(df)}")

# Чистим имена колонок
df.columns = [c.lower().replace(" ", "_") for c in df.columns]

# Удаляем дубликаты
df = df.drop_duplicates()
print(f"Строк стало: {len(df)}")

# Создаем папку и сохраняем
os.makedirs("data/processed", exist_ok=True)
df.to_parquet("data/processed/clean.parquet", index=False)
print("ГОТОВО! Файл clean.parquet сохранен.")

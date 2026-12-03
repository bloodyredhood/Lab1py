import pandas as pd
import numpy as np
import os

print("1. Чтение файла...")
df = pd.read_csv('../data/raw/marinefish_data.csv')
initial_rows = len(df)
print(f"   Исходное число строк: {initial_rows}")

print("2. Очистка имен столбцов...")
df.columns = [c.lower().replace(' ', '_') for c in df.columns]

print("3. Удаление дубликатов...")
df = df.drop_duplicates()
removed = initial_rows - len(df)
print(f"   Удалено дубликатов: {removed}")

print("4. Сохранение в Parquet...")
os.makedirs('../data/processed', exist_ok=True)
df.to_parquet('../data/processed/clean.parquet', index=False)

print(f"ГОТОВО! Было {initial_rows}, стало {len(df)} строк.")
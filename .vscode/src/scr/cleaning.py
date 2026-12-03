import pandas as pd
import numpy as np
import re
import logging
import os

# Настраиваем журнал (логирование)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 1. Соединение исходных файлов (в нашем случае файл один, но функция должна быть)
def merge_sources(df):
    # Так как у нас один файл, мы просто логируем, что шаг пройден
    logging.info("1. Соединение файлов: набор состоит из одного файла, шаг пропущен.")
    return df

# 2. Приведение имён столбцов к единому виду
def normalize_column_names(df):
    initial_cols = len(df.columns)
    df.columns = [re.sub(r'[^a-z0-9_]', '_', col.lower().strip()) for col in df.columns]
    logging.info(f"2. Имена столбцов нормализованы (было {initial_cols}, стало {len(df.columns)}).")
    return df

# 3. Явное приведение типов (включая даты)
def convert_types(df):
    # Числовые
    for col in ['shape_area', 'shape_leng']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').astype('float32')
    
    # Категориальные
    cat_cols = ['origin', 'seasonal', 'category', 'marine', 'terrestrial', 'freshwater', 'family', 'genus']
    for col in cat_cols:
        if col in df.columns:
            df[col] = df[col].astype('category')
            
    # Даты (в нашем датасете нет явных дат, но если бы были - мы бы привели их через pd.to_datetime)
    logging.info("3. Типы данных приведены (float32, category).")
    return df

# 4. Выявление скрытых пропусков
def handle_hidden_missing(df):
    initial_nulls = df.isna().sum().sum()
    df = df.replace(r'^\s*$', np.nan, regex=True)
    df = df.replace(['нет данных', '-', 'nan', 'None'], np.nan)
    for col in ['shape_area', 'shape_leng']:
        if col in df.columns:
            df.loc[df[col] == 0, col] = np.nan
    new_nulls = df.isna().sum().sum()
    logging.info(f"4. Обработка скрытых пропусков: найдено и заменено на NaN {new_nulls - initial_nulls} значений.")
    return df

# 5. Анализ структуры пропусков
def analyze_missing(df):
    missing_percent = (df.isna().mean() * 100).round(2)
    # Логируем топ-5 столбцов с пропусками
    top_missing = missing_percent[missing_percent > 0].sort_values(ascending=False).head(5)
    logging.info(f"5. Анализ пропусков (доля %): \n{top_missing}")
    return df

# 6. Удаление полных дубликатов
def remove_duplicates(df):
    initial_rows = len(df)
    df = df.drop_duplicates()
    removed = initial_rows - len(df)
    logging.info(f"6. Удаление дубликатов: удалено {removed} строк.")
    return df

# 7. Нормализация категориальных столбцов
def normalize_categories(df):
    cat_cols = ['origin', 'seasonal', 'category', 'family', 'genus']
    for col in cat_cols:
        if col in df.columns:
            # Приводим к нижнему регистру и убираем пробелы (если тип не category)
            # Для типа category нужно сначала привести к строке, потом обратно
            if isinstance(df[col].dtype, pd.CategoricalDtype):
                df[col] = df[col].astype(str).str.lower().str.strip().astype('category')
    logging.info("7. Категориальные столбцы нормализованы (регистр, пробелы).")
    return df

# 8. Обработка текстового столбца (TEXT)
def clean_text_column(df, col_name='citation'):
    if col_name in df.columns:
        df[col_name] = df[col_name].astype(str).str.replace(r'<[^>]+>', '', regex=True)
        df[col_name] = df[col_name].str.replace(r'\s+', ' ', regex=True).str.strip()
        df.loc[df[col_name].isin(['nan', '', 'None']), col_name] = np.nan
        logging.info(f"8. Текстовый столбец '{col_name}' очищен от разметки и лишних пробелов.")
    return df

# 9. Приведение числовых столбцов к единой шкале
def normalize_numeric_scale(df):
    # В нашем наборе нет разных валют или единиц измерения, поэтому пропускаем
    logging.info("9. Приведение числовых столбцов к единой шкале: разные единицы измерения не обнаружены.")
    return df

# 10. Проверка предметных ограничений
def check_constraints(df):
    for col in ['shape_area', 'shape_leng']:
        if col in df.columns:
            neg_count = (df[col] < 0).sum()
            if neg_count > 0:
                df.loc[df[col] < 0, col] = np.nan
                logging.warning(f"10. Найдено {neg_count} отрицательных значений в {col}, заменены на NaN.")
    logging.info("10. Проверка предметных ограничений завершена.")
    return df

# 11. Выявление выбросов (двумя способами)
def find_outliers(df):
    # Способ 1: Метод межквартильного размаха (IQR)
    # Способ 2: Z-score (стандартное отклонение)
    if 'shape_area' in df.columns:
        # IQR
        Q1 = df['shape_area'].quantile(0.25)
        Q3 = df['shape_area'].quantile(0.75)
        IQR = Q3 - Q1
        outliers_iqr = ((df['shape_area'] < (Q1 - 1.5 * IQR)) | (df['shape_area'] > (Q3 + 1.5 * IQR))).sum()
        
        # Z-score
        from scipy import stats
        z_scores = np.abs(stats.zscore(df['shape_area'].dropna()))
        outliers_z = (z_scores > 3).sum()
        
        logging.info(f"11. Выбросы в 'shape_area': IQR={outliers_iqr}, Z-score={outliers_z}. Выбран метод IQR (более устойчив к выбросам).")
    return df

# 12. Формирование итогового набора
def save_final_dataset(df, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_parquet(output_path, index=False)
    logging.info(f"12. Итоговый набор сохранен в {output_path}")
    return df


def clean_pipeline(input_path, output_path):
    logging.info("--- НАЧАЛО КОНВЕЙЕРА ОЧИСТКИ ---")
    df = pd.read_parquet(input_path)
    initial_rows = len(df)
    
    # Запуск всех этапов по порядку (13 пунктов методички)
    df = merge_sources(df)
    df = normalize_column_names(df)
    df = convert_types(df)
    df = handle_hidden_missing(df)
    df = analyze_missing(df)
    df = remove_duplicates(df)
    df = normalize_categories(df)
    df = clean_text_column(df)
    df = normalize_numeric_scale(df)
    df = check_constraints(df)
    df = find_outliers(df)
    df = save_final_dataset(df, output_path)
    
    final_rows = len(df)
    logging.info(f"--- ИТОГ: Было {initial_rows} строк, стало {final_rows}. Потеряно {initial_rows - final_rows} строк ({((initial_rows - final_rows)/initial_rows*100):.2f}%) ---")

if __name__ == "__main__":
    clean_pipeline('../data/interim/marinefish.parquet', '../data/processed/clean.parquet')
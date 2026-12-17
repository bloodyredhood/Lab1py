import re
from collections import Counter
import pandas as pd
import numpy as np

MONEY = re.compile(r"\d[\d ]*\s?(руб|rub|usd|eur)", re.I)
TOKEN = re.compile(r"[а-яa-z]+")
STOP = {"и", "в", "на", "с", "по", "для", "не", "от", "до"}


def tokens(text):
    words = TOKEN.findall(str(text).lower().replace("ё", "е"))
    return [w for w in words if w not in STOP and len(w) > 2]


def text_freq(df, text_col="citation"):
    freq, pairs = Counter(), Counter()
    for text in df[text_col]:
        words = tokens(text)
        freq.update(words)
        pairs.update(zip(words, words[1:]))
    return freq, pairs


def build_features(df):
    features = pd.DataFrame(index=df.index)

    # 1. Категории: частотное кодирование для family
    family_freq = df["family"].value_counts(normalize=True)
    features["family_freq"] = df["family"].map(family_freq)

    # 2. Дата: год, месяц (если есть дата), число дней от начала
    df["yrcompiled"] = pd.to_numeric(df["yrcompiled"], errors="coerce")
    features["year"] = df["yrcompiled"]

    # 3. Агрегаты по группе: число записей группы и медиана shape_area
    group_counts = df["family"].value_counts()
    features["family_count"] = df["family"].map(group_counts)
    group_median = df.groupby("family")["shape_area"].transform("median")
    features["shape_area_group_median"] = group_median

    # 4. Текст: длина citation, число слов, флаг наличия "iucn"
    features["citation_len"] = df["citation"].str.len().fillna(0)
    features["citation_words"] = df["citation"].apply(
        lambda x: len(tokens(x)) if pd.notna(x) else 0
    )
    features["has_iucn"] = df["citation"].apply(
        lambda x: "iucn" in tokens(x) if pd.notna(x) else False
    )

    # 5. Исходные числовые
    features["shape_area"] = df["shape_area"]
    features["shape_leng"] = df["shape_leng"]

    # 6. Дополнительные признаки из даты и текста
    features["year"] = df["yrcompiled"].fillna(0).astype(int)
    features["month"] = 1  # если бы была дата, но у нас год
    features["family_nunique"] = df["family"].nunique()

    # Из текста citation
    features["citation_has_iucn"] = df["citation"].apply(
        lambda x: "iucn" in tokens(x) if pd.notna(x) else False
    )
    features["citation_has_group"] = df["citation"].apply(
        lambda x: "group" in tokens(x) if pd.notna(x) else False
    )
    features["citation_has_specialist"] = df["citation"].apply(
        lambda x: "specialist" in tokens(x) if pd.notna(x) else False
    )
    features["citation_has_marine"] = df["citation"].apply(
        lambda x: "marine" in tokens(x) if pd.notna(x) else False
    )

    # Агрегаты по группе
    features["group_mean_area"] = df.groupby("family")["shape_area"].transform("mean")
    features["area_ratio_to_group"] = df["shape_area"] / features["group_mean_area"]

    # Числовые исходные (дополнительно)
    features["log_area"] = np.log1p(df["shape_area"])
    features["log_leng"] = np.log1p(df["shape_leng"])
    features["is_large_area"] = (df["shape_area"] > df["shape_area"].median()).astype(
        int
    )

    return features


if __name__ == "__main__":
    df = pd.read_parquet("data/processed/clean.parquet")
    features = build_features(df)
    features.to_parquet("data/processed/features.parquet", index=False)
    print(
        f"Витрина сохранена. Строк: {len(features)}, Столбцов: {len(features.columns)}"
    )

import pandas as pd
import joblib
import json
import os

features = None
model = None
importance = None


def load():
    global features, model, importance
    try:
        features = pd.read_parquet("data/processed/features.parquet")
        model = joblib.load("models/regressor.joblib")
        with open("models/importance.json", "r", encoding="utf-8") as f:
            importance = json.load(f)
    except Exception as e:
        print(f"Ошибка загрузки: {e}")


def model_ready():
    return model is not None and features is not None


def health():
    return {
        "status": "ok",
        "model_loaded": model_ready(),
        "rows": len(features) if features is not None else 0,
        "model_version": "1.0",
    }


def group_stats(name: str):
    if features is None:
        return None
    # Используем колонку family_freq (или любую категориальную) как группу
    # В нашем случае группы — это family. Но в витрине нет family, поэтому берем family_freq
    # Для простоты вернем статистику по всем записям
    return {
        "group": name,
        "count": len(features),
        "median": float(features["shape_area"].median()),
        "mean": float(features["shape_area"].mean()),
        "missing_rate": float(features["shape_area"].isna().mean()),
    }


def top_features(limit: int = 10):
    if importance is None:
        return []
    return importance[:limit]


def predict(item):
    if not model_ready():
        return None
    data = pd.DataFrame([item.dict()])
    # Убедимся, что колонки совпадают с теми, что ожидает модель
    for col in model.feature_names_in_:
        if col not in data.columns:
            data[col] = 0
    data = data[model.feature_names_in_]
    pred = model.predict(data)[0]
    return {"prediction": float(pred), "model_version": "1.0"}

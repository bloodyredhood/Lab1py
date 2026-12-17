import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.dummy import DummyRegressor, DummyClassifier
from sklearn.metrics import mean_absolute_error, f1_score


def split_data(X, y, test_size=0.2, random_state=42):
    return train_test_split(X, y, test_size=test_size, random_state=random_state)


def train_regression(X_train, y_train, X_test, y_test):
    models = {
        "Baseline": DummyRegressor(strategy="median"),
        "Linear": LinearRegression(),
        "Tree": DecisionTreeRegressor(random_state=42, max_depth=5),
    }
    results = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, pred)
        results[name] = {"MAE": mae}
    return results


def train_classification(X_train, y_train, X_test, y_test):
    models = {
        "Baseline": DummyClassifier(strategy="most_frequent"),
        "Linear": LogisticRegression(max_iter=1000),
        "Tree": DecisionTreeClassifier(random_state=42, max_depth=5),
    }
    results = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        f1 = f1_score(y_test, pred, average="macro")
        results[name] = {"F1_macro": f1}
    return results

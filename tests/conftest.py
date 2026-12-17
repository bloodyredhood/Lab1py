import pandas as pd
import joblib
import os
import pytest


@pytest.fixture(scope="session")
def api_env(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("data")
    df = pd.read_parquet("data/processed/features.parquet").head(50)
    features_path = tmp / "features.parquet"
    df.to_parquet(features_path)
    model_path = "models/regressor.joblib"
    importance_path = "models/importance.json"
    os.environ["FEATURES_PATH"] = str(features_path)
    os.environ["MODEL_PATH"] = model_path
    os.environ["IMPORTANCE_PATH"] = importance_path
    yield

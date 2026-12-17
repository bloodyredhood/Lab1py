import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score


def prepare_features(features_df):
    # Убираем целевую переменную и ключи, если они есть
    exclude = ["shape_area", "id_no", "sci_name"]
    cols = [c for c in features_df.columns if c not in exclude]
    X = features_df[cols].select_dtypes(include=[np.number]).fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, cols


def kmeans_search(X_scaled, k_range=range(2, 11)):
    results = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertia = km.inertia_
        sil = silhouette_score(X_scaled, labels) if k > 1 else np.nan
        results.append({"k": k, "inertia": inertia, "silhouette": sil})
    return pd.DataFrame(results)


def dbscan_search(X_scaled, eps_values):
    results = []
    for eps in eps_values:
        db = DBSCAN(eps=eps, min_samples=5)
        labels = db.fit_predict(X_scaled)
        noise_share = (labels == -1).mean()
        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        results.append(
            {"eps": eps, "n_clusters": n_clusters, "noise_share": noise_share}
        )
    return pd.DataFrame(results)

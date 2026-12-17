import pandas as pd
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose


def build_series(df, date_col, freq="Y"):
    counts = df.set_index(date_col).resample(freq).size()
    return counts.rename("records")


def smooth_series(series, window=4):
    return pd.DataFrame(
        {
            "series": series,
            "rolling_mean": series.rolling(window, center=True).mean(),
            "rolling_median": series.rolling(window, center=True).median(),
            "ewm": series.ewm(alpha=0.3).mean(),
        }
    )


def decompose_series(series, period=7):
    parts = seasonal_decompose(series, model="additive", period=period)
    resid = parts.resid.dropna()
    spread = 1.4826 * (resid - resid.median()).abs().median()
    outliers = resid[(resid - resid.median()).abs() > 3 * spread]
    return parts, outliers


def find_breakpoints(series, w=4):
    diffs = []
    for i in range(w, len(series) - w):
        before = series.iloc[i - w : i].mean()
        after = series.iloc[i : i + w].mean()
        diffs.append((series.index[i], abs(after - before)))
    diffs.sort(key=lambda x: x[1], reverse=True)
    return diffs[:5]


def autocorr_series(series, lags=7):
    # Ряд без тренда: разность соседних периодов
    diff_series = series.diff().dropna()
    return {lag: diff_series.autocorr(lag) for lag in range(1, lags + 1)}

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, kruskal
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportions_ztest


def bootstrap_median(values, n_boot=2000, seed=42):
    rng = np.random.default_rng(seed)
    values = np.asarray(values, dtype="float64")
    values = values[~np.isnan(values)]
    medians = np.empty(n_boot)
    for i in range(n_boot):
        sample = rng.choice(values, size=len(values))
        medians[i] = np.median(sample)
    return np.percentile(medians, [2.5, 97.5])


def mw_test(group1, group2):
    return mannwhitneyu(group1, group2, alternative="two-sided")


def kruskal_test(groups_dict):
    return kruskal(*groups_dict.values())


def holm_correction(p_values):
    reject, adjusted, _, _ = multipletests(p_values, method="holm")
    return reject, adjusted


def z_test_proportions(count1, nobs1, count2, nobs2):
    counts = np.array([count1, count2])
    nobs = np.array([nobs1, nobs2])
    stat, pval = proportions_ztest(counts, nobs)
    return stat, pval

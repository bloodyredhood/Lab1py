import pandas as pd
import numpy as np

def find_anomalies(df, col='shape_area'):
    # Правило 1: межквартильный размах (IQR)
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    mask_iqr = (df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))
    
    # Правило 2: z-оценка (модуль > 3)
    mean = df[col].mean()
    std = df[col].std()
    z_scores = np.abs((df[col] - mean) / std)
    mask_z = z_scores > 3
    
    # Пересечение
    mask_both = mask_iqr & mask_z
    
    return mask_iqr, mask_z, mask_both, mask_iqr.sum(), mask_z.sum(), mask_both.sum()
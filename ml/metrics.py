"""Agreement statistics between a method and the tension meter (all in kgf)."""
import numpy as np


def agreement(pred, ref):
    pred, ref = np.asarray(pred, float), np.asarray(ref, float)
    err = pred - ref
    return dict(
        n=len(err),
        bias=err.mean(),                                   # positive = method reads high
        mae=np.abs(err).mean(),
        rmse=np.sqrt((err ** 2).mean()),
        mape=np.mean(np.abs(err) / ref) * 100,
        loa_low=err.mean() - 1.96 * err.std(ddof=1),       # Bland-Altman limits of agreement
        loa_high=err.mean() + 1.96 * err.std(ddof=1),
        r2=np.corrcoef(pred, ref)[0, 1] ** 2,
    )

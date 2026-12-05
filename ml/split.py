"""Step 7: train/test folds that keep repeated measurements of one spoke on the same side.

The dataset has no spoke_label yet, so repeats are approximated by identical tension readings
(the same spoke measured twice gives the same dial reading). Replace `groups` with spoke_label
(or wheel id) as soon as the collection site records it.
"""
import numpy as np
from sklearn.model_selection import GroupKFold

import config


def groups_from(df):
    if "spoke_label" in df and df.spoke_label.notna().all():
        return df.spoke_label.astype(str).to_numpy()
    return df.tension_kgf.round(2).astype(str).to_numpy()


def folds(df, n_folds=config.N_FOLDS):
    g = groups_from(df)
    n = min(n_folds, len(np.unique(g)))
    return list(GroupKFold(n_splits=n).split(np.zeros(len(df)), groups=g))

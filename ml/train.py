"""Steps 7-11: cross-validated comparison of
   (a) physics model (simply supported beam),
   (b) single-coefficient calibration T = k f0^2   (method 3),
   (c) CNN residual model: T = T_physics + dT_CNN.
Every number is an out-of-fold prediction: a clip is never predicted by a model that saw it.

Usage: python train.py DATA_DIR [--wheel front] [--environment quiet] [--limit 50]
Writes outputs/cv_predictions.csv, outputs/cv_metrics.csv and outputs/cv_scatter.png.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from tensorflow import keras

import config
from augment import make_copies
from metrics import agreement
from model import build
from prepare import prepare
from spectrogram import log_spectrogram
from split import folds, groups_from

PHYS_COLS = ["T_pinned", "f0", "spoke_length_mm", "temperature_c"]


def stack_specs(specs):
    return np.stack(specs)[..., None]          # add the channel axis: (n, freq, time, 1)


def train_fold(train, rng):
    """Fit one CNN on the training part of a fold (with an inner validation split for early stopping)."""
    g = groups_from(train)
    uniq = rng.permutation(np.unique(g))
    val_groups = set(uniq[: max(1, len(uniq) // 6)])
    is_val = np.array([x in val_groups for x in g])
    fit, val = train[~is_val], train[is_val]

    # augmentation only on the clips used for fitting
    specs, phys, target = [], [], []
    for r in fit.itertuples():
        y = r.tension_kgf - r.T_pinned
        p = [getattr(r, c) for c in PHYS_COLS]
        for clip in [r.clip, *make_copies(r.clip, rng)]:
            specs.append(log_spectrogram(clip))
            phys.append(p)
            target.append(y)
    xs, xp, y = stack_specs(specs), np.array(phys, np.float32), np.array(target, np.float32)

    model = build(xs.shape[1:], xp.shape[1])
    model.get_layer("phys_norm").adapt(xp)
    stop = keras.callbacks.EarlyStopping(monitor="val_loss", patience=40, restore_best_weights=True)
    model.fit([xs, xp], y, epochs=config.EPOCHS, batch_size=config.BATCH, verbose=0, callbacks=[stop],
              validation_data=([stack_specs(list(val.spec)), val[PHYS_COLS].to_numpy(np.float32)],
                               (val.tension_kgf - val.T_pinned).to_numpy(np.float32)))
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("--wheel")
    ap.add_argument("--environment")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default="outputs")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    keras.utils.set_random_seed(config.SEED)
    rng = np.random.default_rng(config.SEED)

    df = prepare(a.data_dir, a.wheel, a.environment, a.limit)
    df = df[np.isfinite(df.f0)].reset_index(drop=True)
    pred_k, pred_cnn = np.full(len(df), np.nan), np.full(len(df), np.nan)

    for i, (tr, te) in enumerate(folds(df)):
        train, test = df.iloc[tr], df.iloc[te]
        # (b) method 3: least-squares k on the training clips only
        k = (train.tension_kgf * train.f0 ** 2).sum() / (train.f0 ** 4).sum()
        pred_k[te] = k * test.f0 ** 2
        # (c) CNN residual
        model = train_fold(train, rng)
        d_t = model.predict([stack_specs(list(test.spec)), test[PHYS_COLS].to_numpy(np.float32)], verbose=0).ravel()
        pred_cnn[te] = test.T_pinned + d_t
        print(f"fold {i + 1}: {len(test)} test clips")

    df["pred_physics"], df["pred_k"], df["pred_cnn"] = df.T_pinned, pred_k, pred_cnn
    methods = {"physics (pinned)": "pred_physics", "method 3 (k f0^2)": "pred_k", "CNN residual": "pred_cnn"}
    table = pd.DataFrame({name: agreement(df[col], df.tension_kgf) for name, col in methods.items()}).T
    print(table.round(2).to_string())
    table.to_csv(out / "cv_metrics.csv")
    df.drop(columns=["clip", "spec"]).to_csv(out / "cv_predictions.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 5), dpi=150)
    for (name, col), c in zip(methods.items(), ["#d9822b", "#7a5195", "#0f6c85"]):
        ax.scatter(df.tension_kgf, df[col], s=16, c=c, label=name)
    lim = [df.tension_kgf.min() * 0.85, df.tension_kgf.max() * 1.15]
    ax.plot(lim, lim, "k--", lw=1, label="y = x (perfect)")
    ax.set_xlabel("Tension meter (kgf)")
    ax.set_ylabel("Predicted (kgf), out-of-fold")
    ax.legend()
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(out / "cv_scatter.png")


if __name__ == "__main__":
    main()

# Spoke tension ML pipeline

Python scripts that read the dataset exported by
[SpokeTension-CollectData](https://github.com/Mostnito/SpokeTension-CollectData)
(`metadata.csv` + `audio/*.mp3`) and compare three ways of turning a tap recording into tension:

1. **Physics model** (Euler-Bernoulli beam, simply supported ends)
2. **Method 3**: one calibration coefficient, `T = k f0^2`
3. **CNN residual model**: `T = T_physics + dT`, where a CNN predicts `dT` from the spectrogram

## Setup

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt     # Windows: .venv\Scripts\pip
```

Unzip the exported dataset into `ml/data/` (ignored by git).

## Run

```bash
python eval_physics.py data --wheel front --environment quiet   # physics baseline only
python train.py data --wheel front --environment quiet          # cross-validated comparison incl. CNN
```

Results go to `outputs/` (metrics CSV, per-clip predictions, scatter plots).

## Files

| Step | File | What it does |
|---|---|---|
| 1 | `load_dataset.py` | read metadata + MP3, resample to 44.1 kHz, data-quality flags |
| 2 | `segment.py` | find the tap, skip the 40 ms click, cut a 0.5 s clip |
| 3 | `f0.py` | fundamental frequency: FFT peak + interpolation + octave check, YIN cross-check |
| 4 | `physics.py` | string / simply supported / clamped models, meter calibration |
| 5 | `spectrogram.py` | log spectrogram 100-2000 Hz, standardised per clip (CNN input) |
| 6 | `eval_physics.py` | physics models vs tension meter |
| 7 | `split.py` | folds that keep repeats of one spoke together |
| 8 | `augment.py` | noise + time shift (never pitch shift: pitch is the label) |
| 9 | `model.py` | CNN: spectrogram branch + physics branch -> dT |
| 10-11 | `train.py` | out-of-fold training and evaluation of all three methods |
| - | `prepare.py`, `metrics.py`, `config.py` | glue, agreement statistics, all settings |

## Known limitations of the current data

- `spoke_label` is empty, so repeats of one spoke are approximated by identical tension readings.
- Only one wheel per wheel type: results cannot yet show how well a model transfers to a new wheel.
- Readings below 50 kgf are outside the meter calibration range (extrapolated).

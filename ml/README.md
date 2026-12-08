# Spoke tension: frequency-to-tension analysis

Python scripts that read the dataset exported by
[SpokeTension-CollectData](https://github.com/Mostnito/SpokeTension-CollectData)
(`metadata.csv` + `audio/*.mp3`). The collected `tension_kgf` is the tension-meter reference.
The scripts compute the tension from the sound and compare it with that reference:

recording -> Fourier transform (FFT) -> fundamental frequency f0 -> physics formula -> tension (kgf)

Three formulas are compared: ideal string, Euler-Bernoulli beam with simply supported ends,
and stiff string with clamped ends.

## Setup

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt     # Windows: .venv\Scripts\pip
```

Unzip the exported dataset into `ml/data/` (ignored by git).

## Run

```bash
python eval_physics.py data --wheel front --environment quiet
```

Results go to `outputs/`: `physics_metrics.csv` and `physics_scatter.png`.

## Files

| Step | File | What it does |
|---|---|---|
| 1 | `load_dataset.py` | read metadata + MP3, resample to 44.1 kHz, data-quality flags |
| 2 | `segment.py` | find the tap, skip the 40 ms click, cut a 0.5 s clip |
| 3 | `f0.py` | fundamental frequency, FFT only: peak in the plausible band + octave check + interpolation (no YIN) |
| 4 | `physics.py` | string / simply supported / clamped formulas, meter calibration |
| 5 | `eval_physics.py` | formulas vs tension meter: bias, MAE, RMSE, Bland-Altman limits, R^2 |
| - | `prepare.py`, `metrics.py`, `config.py` | glue, agreement statistics, all settings |

## Known limitations of the current data

- `spoke_label` is empty, so repeats of one spoke cannot be identified.
- Rear-wheel clips do not follow the frequency-tension relation yet (see the analysis notes); use the front wheel first.
- Readings below 50 kgf are outside the meter calibration range (extrapolated).

"""Shared settings for the spoke-tension ML pipeline. Change values here, not inside the scripts."""

# Audio
SAMPLE_RATE = 44100          # every clip is resampled to the Android app's rate
SKIP_S = 0.040               # drop the first 40 ms after the tap (broadband impact click)
CLIP_S = 0.50                # length of the analysed ring after the click

# Spoke material (stainless steel)
RHO = 7900.0                 # density, kg/m^3
E = 200e9                    # Young's modulus, Pa
G = 9.80665                  # N per kgf

# Plausible tension range, used only to limit the f0 search band
T_MIN_KGF, T_MAX_KGF = 30.0, 250.0

# Tension-meter calibration (pooled quadratic fit for 2.0 mm spokes, see bike-tension-converter)
METER_COEF = (24.9188245263, -82.725920818, 98.8177989573)
METER_KGF_RANGE = (50.0, 150.0)   # outside this the fit is extrapolated

# Spectrogram (CNN input)
N_FFT = 2048                 # 46 ms window -> 21.5 Hz per bin
HOP = 256                    # 5.8 ms between columns
F_LO, F_HI = 100.0, 2000.0   # keep the fundamental and the first few overtones

# Training
SEED = 0
N_FOLDS = 5
AUG_COPIES = 4               # augmented copies per training clip
EPOCHS = 300
BATCH = 16

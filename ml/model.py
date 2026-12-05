"""Step 9: the CNN. It predicts the residual dT = T_meter - T_physics, not the tension itself.

Two inputs:
  spectrogram (freq x time x 1) -> convolution branch: learns sound patterns (decay, beating, overtones)
  physics vector                -> numbers the sound cannot tell: T_physics, spoke length, temperature
"""
from tensorflow import keras
from tensorflow.keras import layers


def build(spec_shape, n_phys):
    spec_in = keras.Input(shape=spec_shape, name="spectrogram")
    phys_in = keras.Input(shape=(n_phys,), name="physics")

    # Convolution: small 3x3 kernels slide over the image; the SAME weights are reused at every
    # position (weight sharing), so a pattern is recognised wherever it appears in time or frequency.
    x = layers.Conv2D(8, 3, padding="same", activation="relu")(spec_in)    # ReLU keeps positive responses
    x = layers.MaxPooling2D(2)(x)                                            # pooling: keep the strongest response per 2x2 area
    x = layers.Conv2D(16, 3, padding="same", activation="relu")(x)          # deeper layer: combines simple patterns
    x = layers.MaxPooling2D(2)(x)
    x = layers.Conv2D(32, 3, padding="same", activation="relu")(x)
    x = layers.GlobalAveragePooling2D()(x)                                   # whole image -> 32 numbers

    p = layers.Normalization(name="phys_norm")(phys_in)                      # put physics inputs on one scale

    h = layers.Concatenate()([x, p])
    h = layers.Dense(32, activation="relu")(h)
    h = layers.Dropout(0.3)(h)                                               # randomly drop units: less memorising
    out = layers.Dense(1, name="delta_t")(h)                                 # dT in kgf

    model = keras.Model([spec_in, phys_in], out)
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss=keras.losses.Huber(delta=5.0), metrics=["mae"])
    return model

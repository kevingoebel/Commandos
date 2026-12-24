"""Makes the sound of waves against a quay, as a loop. Run from the project folder:

    blender -b --factory-startup -P art_source/mission_02/sea_sound.py"""
import os
import aud
import numpy as np

RATE, SECONDS = 44100, 24
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "audio", "sea_loop.ogg"))
rng = np.random.default_rng(7)
n = RATE * SECONDS
hertz = np.fft.rfftfreq(n, 1 / RATE)


def hiss(low, high, slope):
    """Noise between two frequencies. Made in one piece from whole waves, so its end meets its start."""
    shape = np.where(hertz > 0, np.maximum(hertz, 1.0) ** -slope, 0) / (1 + (low / np.maximum(hertz, 1)) ** 4) / (1 + (hertz / high) ** 4)
    sound = np.fft.irfft(shape * np.exp(2j * np.pi * rng.random(len(hertz))), n)
    return sound / np.abs(sound).max()


t = np.arange(n) / n
swell = lambda count, shift, sharp: (.5 + .5 * np.sin(2 * np.pi * (count * t + shift))) ** sharp
channels = []
for side in (0, .07):
    channels.append(.55 * hiss(60, 500, .6) * (.45 + .55 * swell(4, side, 2)) + .40 * hiss(300, 2600, .5) * (.10 + swell(4, side - .06, 5) + .5 * swell(7, side + .3, 7)) + .10 * hiss(1500, 7000, .3) * (.1 + swell(4, side - .10, 8)))
wave = np.stack(channels, 1)
wave *= .5 / np.abs(wave).max()
aud.Sound.buffer(wave.astype(np.float32), RATE).write(OUT, RATE, aud.CHANNELS_STEREO, aud.FORMAT_FLOAT32, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 128000)

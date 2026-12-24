"""Makes the sounds of mission 3 from the recordings named in CREDITS.md. Run from the project
folder, with a folder that holds them as yell/*.wav, fire/fire.wav and park/birds.wav:

    blender -b --factory-startup -P art_source/mission_03/sounds.py -- <folder>"""
import os, sys
import aud
import numpy as np

RATE = 44100
FOLDER = sys.argv[sys.argv.index("--") + 1]
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "audio"))
rng = np.random.default_rng(3)


def read(name):
    sound = aud.Sound.file(os.path.join(FOLDER, name)).resample(RATE, 0)
    return np.array(sound.data(), np.float64)


def write(name, wave, peak, bits=96000):
    wave = wave if wave.ndim == 2 else wave[:, None]
    wave = wave * (peak / np.abs(wave).max())
    channels = aud.CHANNELS_STEREO if wave.shape[1] == 2 else aud.CHANNELS_MONO
    aud.Sound.buffer(wave.astype(np.float32), RATE).write(os.path.join(OUT, name + ".ogg"), RATE, channels, aud.FORMAT_FLOAT32, aud.CONTAINER_OGG, aud.CODEC_VORBIS, bits)
    print("wrote", name, round(len(wave) / RATE, 2), "s, rms", round(float(np.sqrt((wave ** 2).mean())), 3))


def band(wave, low, high):
    """Keeps the frequencies in between."""
    hertz = np.fft.rfftfreq(len(wave), 1 / RATE)
    keep = 1 / (1 + (low / np.maximum(hertz, 1)) ** 6) / (1 + (hertz / high) ** 6)
    return np.fft.irfft(np.fft.rfft(wave, axis=0) * (keep[:, None] if wave.ndim == 2 else keep), len(wave), axis=0)


def loop(wave, seconds, fade=2.0):
    """Blends what follows the end into the beginning."""
    n, f = int(seconds * RATE), int(fade * RATE)
    k = np.linspace(0, 1, f)[:, None]
    result = wave[:n].copy()
    result[:f] = wave[:f] * np.sqrt(k) + wave[n:n + f] * np.sqrt(1 - k)
    return result


# Soldiers call without words, and the alarm is a whistle.
for name, source in (("voice_grunt", "3grunt2"), ("voice_shout", "1yell4"), ("voice_yell", "yell4")):
    wave = band(read(f"yell/{source}.wav").mean(axis=1), 90, 9000)
    write(name, wave, .7)
t = np.arange(int(1.5 * RATE)) / RATE
trill = .5 + .5 * np.sin(2 * np.pi * 38 * t)
tone = 2900 + 170 * trill
phase = 2 * np.pi * np.cumsum(tone) / RATE
blow = np.clip(t / .03, 0, 1) * np.clip((1.45 - t) / .12, 0, 1) * (1 - .75 * np.exp(-((t - .52) / .035) ** 2))
air = band(rng.normal(size=len(t)), 2200, 5200)
write("voice_whistle", (np.sin(phase) * (.45 + .55 * trill) + .25 * np.sin(2 * phase) * trill + air * .22) * blow, .6)

# A lock torn from bamboo: a few cracks, and splinters.
t = np.arange(int(.9 * RATE)) / RATE
crack = np.zeros_like(t)
for at, loud, tone in ((0, 1, 900), (.055, .7, 1500), (.13, .9, 700), (.24, .4, 2100), (.31, .3, 1700)):
    d = np.clip(t - at, 0, None) * (t >= at)
    crack += (t >= at) * loud * (rng.normal(size=len(t)) * np.exp(-d * 85) + .8 * np.sin(2 * np.pi * tone * d) * np.exp(-d * 60) + .7 * np.sin(2 * np.pi * 130 * d) * np.exp(-d * 28))
write("break_wood", band(crack, 80, 7000), .7)

write("fire_loop", loop(read("fire/fire.wav").mean(axis=1)[:, None], 12), .5)
birds = read("park/birds.wav")
start = 20 * RATE
write("jungle_loop", loop(band(birds[start:start + 46 * RATE], 1400, 9000), 40, 4), .5, 128000)

# The valley's sounds, from CC0 field recordings: wind, a forest, birds, a
# stream, a car's engine and road noise, footsteps on stone and a horn.
# Each is downloaded once into the cache and checked against its SHA-256,
# then written to the folder given last on Blender's command line as
# 16-bit mono WAV at 48 kHz: the beds and the engine as loops whose ends
# are crossfaded into their starts, levelled to one loudness, and the
# short sounds trimmed of silence. Run in the background with this
# script as Blender's Python, the folder after the arguments' separator.
# Who recorded what is in THIRD_PARTY_NOTICES.md.
import hashlib
import os
import subprocess
import sys
import urllib.request
import wave

import aud
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "..", "fun-out", "blender-cache", "sounds")
RATE = 48000
OGA = "https://opengameart.org/sites/default/files/"

# Each source: its file in the cache, where it comes from and its SHA-256.
SOURCES = {
    "wind": ("wind1.wav", OGA + "wind1.wav",
             "a2856f794fbf77e05f8241dc4adeade7f62fa21c3c9dc49f7725b6c6218060c3"),
    "birds": ("birds.ogg", OGA + "birds-isaiah658_0.ogg",
              "359e4e3f9da9d75aac64cede511c7e3ef8b461f9d9f8c230f8f80e44c4b3e35f"),
    "forest": ("forest.mp3", OGA + "Forest_Ambience.mp3",
               "9850aa1d0d5d66bd9c5daf8bb77c6d852e01f2f4de22f283bd5621e8bed13b75"),
    "stream": ("stream.wav", "https://upload.wikimedia.org/wikipedia/commons/5/54/"
               "433589_jackthemurray_stream-river-water-up-close.wav",
               "be201d2fd0d110fc3ef5d8af060e5ac48439fd54e9f26ce6b69825182748a95b"),
    "car": ("car1.wav", OGA + "car1.wav",
            "85d1ca20f95244c558b57e2be465c8efcf2f7425bb54049e9eddcbec7f1739af"),
    "car_pack": ("car_pack.zip", OGA + "car_sound_effects_pack.zip",
                 "8c9b3e378fc23bdabb7e417308db88a415bff1eec409529c99b63fd5612cd887"),
    "footsteps": ("footsteps.7z", OGA + "Fantozzi-footsteps.7z",
                  "415d360e0911c1c1c5355ee94023b772e6f4044f59b9b580610e7dbffd1840fd"),
}


def source(name):
    """The path of source `name` in the cache, downloaded and checked the
    first time it's asked for."""
    file, url, want = SOURCES[name]
    path = os.path.join(CACHE, file)
    if os.path.exists(path) and sha256(path) == want:
        return path
    os.makedirs(CACHE, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "whirlwind-assets"})
    data = urllib.request.urlopen(req, timeout=300).read()
    if hashlib.sha256(data).hexdigest() != want:
        sys.exit("sounds: %s doesn't match its checksum" % url)
    open(path, "wb").write(data)
    return path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def unpacked(name):
    """The folder source archive `name` unpacks into, unpacked once."""
    archive = source(name)
    folder = archive + ".d"
    if not os.path.isdir(folder):
        os.makedirs(folder)
        # Windows ships a tar that reads zips and 7z; elsewhere bsdtar does.
        tar = os.path.join(os.environ.get("SYSTEMROOT", ""), "System32", "tar.exe")
        subprocess.run([tar if os.path.exists(tar) else "bsdtar", "-xf", archive, "-C", folder], check=True)
    return folder


def find(folder, file):
    for dp, _, fs in os.walk(folder):
        if file in fs:
            return os.path.join(dp, file)
    sys.exit("sounds: no %s in %s" % (file, folder))


def mono(path):
    """The samples at `path`, mixed to one channel at RATE, -1 to 1."""
    s = aud.Sound(path).resample(RATE, True).rechannel(aud.CHANNELS_MONO)
    return s.data()[:, 0].astype(np.float64)


def loop(x, start, seconds, fade):
    """`seconds` of `x` from `start` that loop: its last `fade` seconds past
    the end crossfaded, at equal power, into its first."""
    a = int(start * RATE)
    n = int(seconds * RATE)
    f = int(fade * RATE)
    part = x[a:a + n + f].copy()
    t = np.linspace(0.0, 1.0, f)
    part[:f] = part[:f] * np.sin(t * np.pi / 2) + part[n:n + f] * np.cos(t * np.pi / 2)
    return part[:n]


def trimmed(x, floor=0.02):
    """`x` without the near silence either side, its ends faded a little."""
    loud = np.nonzero(np.abs(x) > floor * np.abs(x).max())[0]
    x = x[max(loud[0] - int(0.005 * RATE), 0):loud[-1] + int(0.03 * RATE)].copy()
    f = min(int(0.004 * RATE), len(x) // 4)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    return x


def level(x, rms=None, peak=None):
    """`x` scaled to a root-mean-square level, or to a peak, in dBFS."""
    if rms is not None:
        x = x * (10 ** (rms / 20) / max(np.sqrt(np.mean(x * x)), 1e-9))
    else:
        x = x * (10 ** (peak / 20) / max(np.abs(x).max(), 1e-9))
    return np.clip(x, -1.0, 1.0)


def write(out, name, x):
    with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767).astype("<i2").tobytes())
    print("SOUND %-12s %6.2f s" % (name, len(x) / RATE))


def main():
    out = sys.argv[-1]
    os.makedirs(out, exist_ok=True)
    # Beds heard all round, each a loop a few times longer than any one
    # gust or call in it, so its repeat isn't heard.
    write(out, "wind", level(loop(mono(source("wind")), 6.0, 40.0, 4.0), rms=-22))
    write(out, "forest", level(loop(mono(source("forest")), 1.0, 38.0, 4.0), rms=-24))
    write(out, "birds", level(loop(mono(source("birds")), 0.5, 26.0, 3.0), rms=-24))
    write(out, "stream", level(loop(mono(source("stream")), 4.0, 30.0, 3.0), rms=-20))
    # A car: its engine turning over, pitched up with speed as it plays,
    # and the roar of tyres on the road from where a passing car is
    # nearest the microphone.
    pack = unpacked("car_pack")
    write(out, "engine", level(loop(mono(find(pack, "Car_Engine_Loop.ogg")), 0.1, 2.5, 0.3), rms=-18))
    car = mono(source("car"))
    window = int(0.25 * RATE)
    power = np.convolve(car * car, np.ones(window) / window, mode="same")
    nearest = int(np.argmax(power)) / RATE
    write(out, "road", level(loop(car, nearest - 0.9, 1.4, 0.4), rms=-18))
    write(out, "horn", level(trimmed(mono(find(pack, "Car_Horn.ogg"))), peak=-3))
    write(out, "door", level(trimmed(mono(find(pack, "Car_Door_Close.ogg"))), peak=-3))
    # Footsteps on stone, each foot three times.
    steps = unpacked("footsteps")
    k = 0
    for foot in "LR":
        for i in "123":
            write(out, "step_%d" % k, level(trimmed(mono(find(steps, "Fantozzi-Stone%s%s.ogg" % (foot, i)))), peak=-6))
            k += 1


main()

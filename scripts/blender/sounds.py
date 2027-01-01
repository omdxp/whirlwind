# The valley's sounds, from CC0 field recordings: wind, a stream, rain, a
# fountain, a market and people talking, birds singing one by one, a
# church bell, a car's engine and road noise, footsteps on stone and a
# horn. Nothing with a sound of its own is left in what's heard all
# round, since a loop with a call or a bell in it is heard to repeat.
# Each is downloaded once into the cache and checked against its SHA-256,
# then written to the folder given last on Blender's command line as
# 16-bit mono WAV at 48 kHz: the beds and the engine as loops whose ends
# are crossfaded into their starts, levelled to one loudness, and the
# short sounds trimmed of silence. Run in the background with this
# script as Blender's Python, the folder after the arguments' separator,
# and before it the word `score` to make only the trailer's music, one
# file for each of the scores it can play to.
# Who recorded what is in THIRD_PARTY_NOTICES.md.
import hashlib
import math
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
    "stream": ("stream.wav", "https://upload.wikimedia.org/wikipedia/commons/5/54/"
               "433589_jackthemurray_stream-river-water-up-close.wav",
               "be201d2fd0d110fc3ef5d8af060e5ac48439fd54e9f26ce6b69825182748a95b"),
    "rain on leaves": ("rain-on-leaves.wav", "https://upload.wikimedia.org/wikipedia/commons/9/92/"
                       "Rain_on_leaves_%28Gravity_Sound%29.wav",
                       "74889f63f762fd50f8a03077b7a79c3a77b4abc22abb8e6837904e501dd7a7eb"),
    "car": ("car1.wav", OGA + "car1.wav",
            "85d1ca20f95244c558b57e2be465c8efcf2f7425bb54049e9eddcbec7f1739af"),
    "car_pack": ("car_pack.zip", OGA + "car_sound_effects_pack.zip",
                 "8c9b3e378fc23bdabb7e417308db88a415bff1eec409529c99b63fd5612cd887"),
    "footsteps": ("footsteps.7z", OGA + "Fantozzi-footsteps.7z",
                  "415d360e0911c1c1c5355ee94023b772e6f4044f59b9b580610e7dbffd1840fd"),
    "peace": ("peace-06.mp3", OGA + "06%20keep%20you%20heart%20close%20to%20your%20chest..mp3",
              "79de2d2e4e806c6cd6b6c915f88f74e1eeafefc3a9734f47dc58bd89bb80f9a4"),
    "sweater weather": ("sweater_weather.zip", OGA + "sweater_weather_-_ogg_vorbis.zip",
                        "f0a2d13ee183c92b82a35f8fb49123b0020cc7ea85eb331190421cfe3b1d3861"),
}

# The trailer's music, cut from a song for guitar and band by bbatv: each
# stretch by where in the trailer it starts and ends, where in the song
# it's from and how much louder it's made, in dB. The song turns every 16
# bars, `TURN` seconds, so every stretch starts on a turn: the guitar
# swells through the clouds, the band comes in over the river, only the
# guitar's left in the rain, it rises again under the water, and the band
# is back as the camera breaks out, till the guitar alone holds the title.
TURN = 27.586
SCORE_LONG = 132.0
SCORE = [
    (0.0, 2 * TURN, 27.908, 0.0),
    (2 * TURN, 3 * TURN, 110.666, 4.0),
    (3 * TURN, 3.5 * TURN, 152.014, 1.0),
    (3.5 * TURN, SCORE_LONG, 248.596, 1.5),
]
# Each is faded to the next just before its first beat, over this long.
SCORE_JOIN = 0.03

# Other scores to the same picture, of one acoustic guitar, by Matthew C.
# Wright: which tune, and its stretches as `SCORE` has them. A phrase
# starts on the storm, and the strongest one as the camera breaks out of
# the river; what's between runs on as it was played wherever it can.
GUITARS = {
    # Quick and picked, its first tune come back as the camera breaks out.
    "wind": ("17 - Whispering Wind.ogg", [
        (0.0, 3.5 * TURN, -0.14, 0.0), (3.5 * TURN, 119.06, 10.27, 2.0), (119.06, SCORE_LONG, 121.17, 1.0)]),
    # Slow and wide apart, with long rests.
    "park": ("01 - Nottoway Park.ogg", [
        (0.0, 3 * TURN, 1.45, 0.0), (3 * TURN, 3.5 * TURN, 94.08, 5.0),
        (3.5 * TURN, 110.94, 79.69, 2.0), (110.94, SCORE_LONG, 118.65, 1.0)]),
    # Between the two, and saddest.
    "leaves": ("16 - Through the Leaves.ogg", [
        (0.0, 3.5 * TURN, -2.78, 0.0), (3.5 * TURN, SCORE_LONG, 85.64, 2.0)]),
}
# How loud each is on the whole, in dB, how much of the hall it's played in
# is heard, how much of the long low wash under it, and how far that rises
# into the camera's breaking out, a chord played backwards.
GUITAR_LOUD = -19.0
HALL = 0.3
WASH = 0.5
SWELL = 0.9
SWELL_LONG = 3.2

# BigSoundBank's recordings, by Joseph Sardin, CC0, each by its number
# there and its SHA-256.
BSB = "https://bigsoundbank.com/UPLOAD/ogg/"
RECORDED = {
    "talk": [
        ("2968", "fb92e80ba0f699093108963bedc147800e417b7e3bfec787dc8713efeccddf31"),
        ("2969", "835e297daf11aca316c76ae8a0484de0d40d1e9dc8a3413dd9c6dba54fab26fe"),
        ("2970", "48492ba991216aeed543f784acf99bdb71b04b724b735c074ca0fdbb549738cd"),
        ("3094", "b743d47eb84badfb43ba1507b0c037d4cdc61bcd2afe9d232133beec38e73b94"),
        ("3095", "b39e4925397156af9c7819e61d1b6b08618deca3d2b8bd199e1838482166f9f8"),
        ("3096", "2ef6dc5896e9ebec3714766903deb51bf1873b8a10e4bf2dd3b5ade350fb14ac"),
        ("3542", "1cbe88a39f25646fa75b129beb75b1013ee295cc199b6794e71892469cf2863f"),
        ("0684", "741a6448e8a2d5bc3372761bfcd95d51175de072c91669253f0f707801bf0942"),
    ],
    "market": [
        ("2728", "e44724348024b127377bddb3dd5f124420e68eb0cf5ef607810eb74166246c28"),
    ],
    "robin": [
        ("1667", "5e11cc2a77253a9a32c7c6053af7c1411632bebdb9f4a58745ee785d1666ce84"),
        ("1668", "bd2247159b24751aa481d6e62138d8ed188088e27fda21d0452fc397314b6a1d"),
        ("1669", "c2a45661b59a8dcd48626c30c2efc7413547f9ff803fd284e4be025e69cadad0"),
        ("1670", "c4d8372ce96b6b507cb2bd7ff90d58c8e9e147e30dc6bca16db384088f05af8d"),
        ("1671", "10573fb6e8c639ef532a5255e02ca498ce9244d8af259936b7c19f1712159d27"),
        ("1672", "056e0f1f6f417d1f7341c5328c6beb2293c5238a7ebfd66fecf25289a2e273b3"),
        ("1673", "7e4602e1b27912a075d307cba76152d963d2c4669739f05a0c8df8c93b5d0cd6"),
    ],
    "blackbird": [
        ("3474", "5123c0aae04fb62ab65485bd9dfe870c0f8e3ed40f1e298ef7d834a20ce734ac"),
        ("3476", "665b833dfccae536ebfa4ee538988db411195e2458ccb486be30e42af2536bb4"),
        ("3478", "fa87a6b923da67e5bc883f90eba8b9b218c3d274fc1f9737364c2652b5e2fd4b"),
        ("3480", "92e253164fdb43f3daabc79847af7c4342531fb406ba601ffd8c5e77e6b0da81"),
        ("3482", "94b5780488601f0e72a5cae3ca306657afa569db1c5d5bec05edf940086d6bff"),
        ("3484", "f36e9e5f01d65044dd62b9072274223778d959aaee6582cf901bd1eb9807066b"),
        ("3486", "9155a7b7b270f6ef8aaf394a4a44d72d9a20e7589cdad61cd01d2a30d2c61de4"),
        ("3488", "fadd3c911cc666aaa48b16c6f118ddfe485bbef6976423c98d743389eeac3ccb"),
    ],
    "blackcap": [
        ("3466", "4361004789e32c4740a7026bcea0c047bf0377a0916531359c37a4598e003e94"),
        ("3467", "8388f9a7742aa432d30e041475effcfb11f3bdd8c2898b9afcf02b33227b99fc"),
        ("3468", "c0943c3ec186e82b51a89398e6166139f5d9d443e2b37e6065943947d348a5b6"),
        ("3470", "4575d1f6f09b72e45ae62b4628c086ebef64b93820d8f8952e1a7b68ca7421f5"),
        ("3472", "4bf87f2cd15053951cd10d4a0f525133e8ff95b1c6418704484f243c74879b1c"),
    ],
    "crow": [
        ("3461", "c3c0d0e75f7ff39180351887c62941874635d63fd3a82e2b28168598e0e9db51"),
        ("3462", "5d2e2756a7266e465aa6fa8ba928d403b5ea76b80217ed210d0f881d28df1bd3"),
        ("3464", "7bc1bdef949d623dda0c5eb2a92221d4f72b4ff1c7626c4efa76264fe690cb99"),
    ],
    "bell": [
        ("3446", "606a7e32ace204e5fbc93f89e200b6c3015451f6f13dafddea46a566c3599116"),
    ],
    # A small drone hanging in the air close by.
    "rotors": [
        ("3546", "17574895a66699d159506c0fed1620713f0b64d98bf5d9b5bc92794aa5b4d5b7"),
    ],
    # Thunder far off and near, and something big going into water.
    "thunder": [
        ("3116", "343c3b60e73893c1c0242d52a5ab436aaf05e5bb588ce352e1d184ab3fcaa709"),
        ("3115", "be21acc153c8c4da54aed4c553ce9262fa9b4a0ff1cb5d308c62f816d0f6734f"),
        ("3179", "87f3b22be7bc756e2b8e605373ce103e9c90a8207e97e47ba7419590054c6aa9"),
    ],
    "splash": [
        ("1519", "ca877585c65d7c2f744eef0260f7897626fcc19c84b441ec1e676d2d919de50f"),
        ("1521", "e41809c5ab0bc344d0237c3df118c6eea16196b63162a82d768c17efd19873f9"),
    ],
    "underwater": [
        ("3430", "3ded6d9b72716d7cc45ef910000fffe1d186173c2760c7c00bb2496a2e7bfa1e"),
    ],
    "fountain": [
        ("1081", "a14afa9c810e0f8ad50e250a57c16bc5cf089324c057fad08112094810cb762d"),
    ],
    # Rain by what it falls on.
    "rain on paving": [
        ("1289", "52663329390a1f093280893372143947f9fb1dd621a415d94711e6ff33503aa0"),
    ],
    "rain on water": [
        ("1290", "72a8ebd83b33f3cd27ccc7b17a9c44b73f7aea0161de68176c182167839b3dbc"),
        ("1291", "648cebc0f3f20322ec74d80a17beb7c26ff50e822fc67b2834630ac8f3a1ddd2"),
    ],
    "rain on canvas": [
        ("2679", "a334eef4f7a333b74d3d3873195fa8d2f4c5dca8e62385a9a0b80315a085dc3b"),
        ("1292", "e3465d0c51605c82b076487cd756df91dde04cf7fbe24e8fe8f0bece3cc42392"),
    ],
}


def recorded(kind):
    """The paths of the recordings of `kind`, downloaded and checked."""
    paths = []
    for number, want in RECORDED[kind]:
        name = "bsb/%s.ogg" % number
        SOURCES[name] = (name, BSB + number + ".ogg", want)
        paths.append(source(name))
    return paths


def source(name):
    """The path of source `name` in the cache, downloaded and checked the
    first time it's asked for."""
    file, url, want = SOURCES[name]
    path = os.path.join(CACHE, file)
    if os.path.exists(path) and sha256(path) == want:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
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


def band(x, low=None, high=None):
    """`x` with only what's over `low` and under `high`, in Hz, each edge
    an octave wide."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    keep = np.ones_like(f)
    if low is not None:
        keep *= np.clip(np.log2(np.maximum(f, 1.0) / low) + 1.0, 0.0, 1.0)
    if high is not None:
        keep *= np.clip(1.0 - np.log2(np.maximum(f, 1.0) / high), 0.0, 1.0)
    return np.fft.irfft(np.fft.rfft(x) * keep, len(x))


def steadiest(x, seconds):
    """Where in `x`, in seconds, the `seconds` with the least coming and
    going in them start: a stretch no cough or shout stands out of."""
    n = int(0.1 * RATE)
    power = 10 * np.log10(np.convolve(x * x, np.ones(n) / n, "same")[::n] + 1e-9)
    w = int(seconds * 10)
    if len(power) <= w:
        return 0.0
    spread = [np.percentile(power[i:i + w], 99) - np.percentile(power[i:i + w], 50) for i in range(0, len(power) - w, 5)]
    return int(np.argmin(spread)) * 0.5


def song(x, longest=7.0):
    """One bird's phrase out of `x`, what's under its voice taken away, its
    end faded where it's cut."""
    x = band(x, low=1100)
    n = int(0.05 * RATE)
    power = np.sqrt(np.convolve(x * x, np.ones(n) / n, "same"))
    loud = np.nonzero(power > 0.22 * np.percentile(power, 99.5))[0]
    a = max(loud[0] - int(0.05 * RATE), 0)
    # To the first long rest after a phrase's worth, or as long as it may.
    end = loud[0]
    for i in loud[::64]:
        if i - end > 0.9 * RATE and end - a > 0.8 * RATE:
            break
        end = i
    x = x[a:min(end + int(0.25 * RATE), a + int(longest * RATE))].copy()
    f = min(int(0.02 * RATE), len(x) // 4)
    g = min(int(0.3 * RATE), len(x) // 3)
    x[:f] *= np.linspace(0, 1, f)
    x[-g:] *= np.linspace(1, 0, g) ** 2
    return x


def held_under(x, most):
    """`x`, which loops, with whatever's louder than `most` turned down to it
    from just before to just after, keeping its shape: cut off flat there
    it would crackle."""
    near = int(0.004 * RATE)
    gain = np.minimum(1.0, most / np.maximum(np.abs(x), 1e-9))
    if gain.min() == 1.0:
        return x
    wide = np.pad(gain, 2 * near, mode="wrap")
    least = np.lib.stride_tricks.sliding_window_view(wide, 2 * near + 1).min(axis=1)
    smooth = np.hanning(2 * near + 3)[1:-1]
    return x * np.convolve(least, smooth / smooth.sum(), mode="valid")


def level(x, rms=None, peak=None, over=18.0):
    """`x` scaled to a root-mean-square level, nothing in it more than
    `over` dB louder, or to a peak, in dBFS."""
    if rms is not None:
        x = x * (10 ** (rms / 20) / max(np.sqrt(np.mean(x * x)), 1e-9))
        return held_under(x, 10 ** (min(rms + over, -2.0) / 20))
    return x * (10 ** (peak / 20) / max(np.abs(x).max(), 1e-9))


def write(out, name, x):
    with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767).astype("<i2").tobytes())
    print("SOUND %-12s %6.2f s" % (name, len(x) / RATE))


def thick(x, copies, seconds):
    """`seconds` of `x` that loop, laid over itself `copies` times from
    places far apart in it: a few drops made the many of a wide surface."""
    fade = 2.0
    room = len(x) / RATE - seconds - fade - 0.1
    first = steadiest(x, seconds + fade)
    return sum(loop(x, (first + room * k / copies) % max(room, 0.01), seconds, fade) for k in range(copies)) / math.sqrt(copies)


def rain(out):
    """Rain as each thing it falls on sounds, from near by, and all of it
    together from far off."""
    paving = mono(recorded("rain on paving")[0])
    write(out, "rain_paving", level(loop(paving, steadiest(paving, 24.0), 20.0, 2.0), rms=-22))
    # On open water every drop is a small round plop, and there are too
    # many to count: a fine seething with plops through it.
    puddle, barrow = (mono(p) for p in recorded("rain on water"))
    seething = level(band(thick(puddle, 5, 23.0), low=300), rms=-22)
    plops = level(band(thick(barrow, 3, 23.0), low=200, high=5000), rms=-22)
    write(out, "rain_water", level(seething + 0.6 * plops, rms=-22))
    leaves = mono(source("rain on leaves"))
    write(out, "rain_leaves", level(band(thick(leaves, 2, 26.0), low=170), rms=-22))
    umbrella, sheet = (mono(p) for p in recorded("rain on canvas"))
    drum = level(loop(umbrella, steadiest(umbrella, 20.0), 17.0, 2.0), rms=-22) + 0.5 * level(thick(sheet, 2, 17.0), rms=-22)
    write(out, "rain_canvas", level(drum, rms=-22))
    # Far off no drop is heard, only a soft wash with its highs gone.
    wash = level(thick(paving, 6, 29.0), rms=-22) + level(thick(leaves, 6, 29.0), rms=-22)
    write(out, "rain_far", level(band(wash, low=90, high=1500), rms=-24))


def cut(whole, stretches):
    """`stretches` of `whole`, one after the other, as long as the trailer."""
    mix = np.zeros((int(SCORE_LONG * RATE), 2))
    join = int(SCORE_JOIN * RATE)
    up = np.sin(np.linspace(0, np.pi / 2, join))[:, None]
    # Room before its first note, and after its last.
    early = 4 * RATE
    whole = np.concatenate([np.zeros((early, 2)), whole, np.zeros((8 * RATE, 2))])
    for start, end, at, gain in stretches:
        # From a little before its beat, so the fade's over as it's struck.
        a = max(int(start * RATE) - join - 240, 0)
        n = min(int(end * RATE) - 240, len(mix)) - a
        first = int((at + 4) * RATE) - (int(start * RATE) - a)
        part = whole[first:first + n].copy()
        part[:join] *= up
        if a + n < len(mix):
            part[n - join:] *= up[::-1]
        mix[a:a + n] += part * 10 ** (gain / 20)
    return mix


def held(mix):
    """`mix` under its peak: turned down smoothly just before anything over."""
    most = 10 ** (-1.0 / 20)
    block = 240
    peaks = np.abs(mix).max(1).reshape(-1, block).max(1)
    need = np.minimum(1.0, most / np.maximum(peaks, 1e-9))
    down = np.array([need[max(k - 4, 0):k + 5].min() for k in range(len(need))])
    down = np.convolve(np.pad(down, 4, "edge"), np.ones(9) / 9, "valid")
    return mix * np.interp(np.arange(len(mix)), (np.arange(len(down)) + 0.5) * block, down)[:, None]


def rung(x, seconds, low, high, seed):
    """What's left ringing of `x` in a place that takes `seconds` to fall
    silent and gives back what's between `low` and `high`, in Hz, as loud
    as `x` is."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(seed)
    size = 1 << math.ceil(math.log2(len(x) + n))
    out = np.empty_like(x)
    for side in range(2):
        tail = rng.normal(size=n) * 10 ** (-3 * t / seconds) * np.minimum(t / 0.012, 1.0)
        tail = band(tail, low=low, high=high)
        out[:, side] = np.fft.irfft(np.fft.rfft(x[:, side], size) * np.fft.rfft(tail, size), size)[:len(x)]
    return out * np.sqrt(np.mean(x * x) / max(np.mean(out * out), 1e-12))


def both(path):
    return aud.Sound(path).resample(RATE, True).data().astype(np.float64)


def guitar(tune, stretches):
    """The score of guitar tune `tune`, in a hall, its own long echo under
    it for a bed, swelling into the camera's breaking out."""
    dry = cut(both(find(unpacked("sweater weather"), tune)), stretches)
    dry *= 10 ** (GUITAR_LOUD / 20) / np.sqrt(np.mean(dry * dry))
    wash = rung(dry, 9.0, 90, 700, 2)
    # Fuller under the storm and the river than under the open valley.
    t = np.arange(len(dry)) / RATE
    full = np.interp(t, [0, 4, 2 * TURN - 4, 2 * TURN + 6, 3.5 * TURN, 4.5 * TURN, SCORE_LONG], [0.6, 0.6, 0.6, 1.0, 1.0, 0.8, 1.0])
    mix = dry + HALL * rung(dry, 2.6, 180, 5200, 1) + WASH * wash * full[:, None]
    burst = int(3.5 * TURN * RATE)
    n = int(SWELL_LONG * RATE)
    chord = np.zeros((n, 2))
    chord[:RATE // 2] = dry[burst:burst + RATE // 2]
    swell = rung(chord, SWELL_LONG, 120, 3000, 3)[::-1] * (np.arange(n) / n)[:, None] ** 1.5
    mix[burst - n:burst] += SWELL * swell
    # Gone by the last picture.
    return mix * np.clip((SCORE_LONG - t) / 3.0, 0.0, 1.0)[:, None] ** 0.7


def written(out, name, mix):
    mix = held(mix)
    with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(mix, -1.0, 1.0) * 32767).astype("<i2").tobytes())
    print("SOUND %-12s %6.2f s, peak %.2f, %.1f dB" % (name, SCORE_LONG, np.abs(mix).max(), 10 * np.log10(np.mean(mix * mix))))


def score(out):
    """The trailer's music, both its channels: the band's as `SCORE` cuts
    it, the guitar's as `GUITARS` does, and the guitar's giving way to the
    band as the camera breaks out."""
    band_plays = cut(both(source("peace")), SCORE)
    written(out, "score", band_plays)
    alone = {name: guitar(*of) for name, of in GUITARS.items()}
    for name, mix in alone.items():
        written(out, "score_" + name, mix)
    burst = int(3.5 * TURN * RATE)
    join = int(SCORE_JOIN * RATE)
    joined = alone["leaves"].copy()
    joined[burst - join:burst] *= np.linspace(1.0, 0.0, join)[:, None]
    joined[burst:] = 0.0
    joined[burst - join:] += band_plays[burst - join:] * np.minimum(np.arange(len(joined) - burst + join) / join, 1.0)[:, None]
    written(out, "score_joined", joined)


def main():
    out = sys.argv[-1]
    os.makedirs(out, exist_ok=True)
    score(out)
    if "score" in sys.argv[sys.argv.index("--") + 1:-1]:
        return
    # Beds heard all round, each a loop a few times longer than any one
    # gust or call in it, so its repeat isn't heard.
    write(out, "wind", level(loop(mono(source("wind")), 6.0, 40.0, 4.0), rms=-22))
    write(out, "stream", level(loop(mono(source("stream")), 4.0, 30.0, 3.0), rms=-20, over=14.0))
    rain(out)
    x = mono(recorded("fountain")[0])
    write(out, "fountain", level(loop(x, steadiest(x, 16.0), min(14.0, len(x) / RATE - 3.0), 2.0), rms=-22))
    # The market's hum, and people talking: each a stretch laid over
    # another of the same people, so voices are heard but no words.
    x = mono(recorded("market")[0])
    write(out, "market", level(band(loop(x, steadiest(x, 40.0), min(36.0, len(x) / RATE - 5.0), 4.0), low=120, high=5000), rms=-24, over=12.0))
    for k, path in enumerate(recorded("talk")):
        x = band(mono(path), low=140, high=3400)
        long = min(18.0, len(x) / RATE / 2 - 2.5)
        first = loop(x, 0.4, long, 2.0)
        second = loop(x, len(x) / RATE / 2, long, 2.0)
        write(out, "talk_%d" % k, level(level(first, rms=-20) + 0.7 * level(second[::1], rms=-20), rms=-21))
    for kind in ("robin", "blackbird", "blackcap", "crow"):
        for k, path in enumerate(recorded(kind)):
            write(out, "%s_%d" % (kind, k), level(song(mono(path), 5.0 if kind == "crow" else 7.0), peak=-5))
    # One stroke of a church's bell, ringing until it's gone: the game
    # strikes it as many times as the hour.
    write(out, "bell", level(trimmed(mono(recorded("bell")[0]), 0.001), peak=-4))
    # A drone's rotors from where it hangs steady before the microphone.
    x = band(mono(recorded("rotors")[0]), low=90)
    write(out, "rotors", level(loop(x, 9.5, 12.0, 1.5), rms=-20))
    for kind in ("thunder", "splash"):
        for k, path in enumerate(recorded(kind)):
            write(out, "%s_%d" % (kind, k), level(trimmed(mono(path), 0.004), peak=-2))
    # What a river sounds like from inside it: a low rush, the hiss of the
    # fall it was recorded under left out.
    x = band(mono(recorded("underwater")[0]), high=380)
    write(out, "underwater", level(loop(x, steadiest(x, 16.0), min(14.0, len(x) / RATE - 3.0), 2.0), rms=-25))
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

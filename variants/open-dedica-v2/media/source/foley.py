"""Original dry assembly Foley for the 300-frame Open Dedica films.

Run with Python 3.12, NumPy and SciPy. Example:
    python -B foley.py --paths ../paths --out .
The path directory supplies B1.json, A2.json and A3.json. Each record is a
sampled translation in mm and a rotation in degrees. Frame 1 starts at zero.
No sampled audio, music, synthesis plug-ins or external assets are used.
The acoustic materials are illustrative. This is not a measurement of noise.
"""
from pathlib import Path
import argparse
import hashlib
import json
import wave

import numpy as np
from scipy import signal

RATE = 48000
FPS = 30
COUNT = 300
STEP = RATE // FPS
LENGTH = COUNT * STEP
MUTE = LENGTH - 3 * RATE // 2
# Seed, shell resonance ratio, exposed metal, group X, tank X, service panel X.
VOICES = {
    "B1": (508163, .89, .69, 0, -68, 26),
    "A2": (274193, 1.04, .93, -18, -60, 60),
    "A3": (361597, .97, 1.0, -21, -61, 73),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def top(x):
    return np.max(np.abs(x))


def db(linear):
    return round(float(20 * np.log10(max(1e-12, float(linear)))), 3)


def band(x, lo, hi):
    sos = signal.butter(2, [lo, hi], btype="bandpass", fs=RATE, output="sos")
    return signal.sosfilt(sos, x, axis=0)


class Foley:
    def __init__(self, model, data):
        seed, self.body, self.metal, self.head, self.tank, self.panel = VOICES[model]
        self.rand = np.random.default_rng(seed)
        self.tracks = {key: np.asarray(row, float) for key, row in data.items()}
        for row in self.tracks.values():
            if row.shape != (COUNT, 4) or not np.isfinite(row).all() or np.any(row[-1]):
                raise ValueError("Expected 300 poses ending at the installed position")
        self.track = np.zeros((LENGTH, 2))
        self.cues = []

    def span(self, part, axis):
        # The last changing interval ends at the first installed pose.
        v = self.tracks[part][:, axis]
        ids = np.flatnonzero(np.diff(v))
        if not len(ids):
            raise ValueError(f"No motion on {part}, axis {axis}")
        return int(ids[0]), int(ids[-1] + 1)

    def place(self, start, wavelet, peak, x):
        # A close, narrow stereo field. X is the nominal lateral offset in mm.
        pan = np.clip(x / 240, -.43, .43)
        wavelet = wavelet * (peak / top(wavelet))
        for channel, sign in enumerate((-1, 1)):
            pos = start + round(15 * max(0, -sign * pan))
            end = pos + len(wavelet)
            if pos < 0 or end >= MUTE:
                raise ValueError("Sound outside the active portion of the edit")
            self.track[pos:end, channel] += wavelet * np.sqrt(1 + sign * pan)

    def sweep(self, part, axis, x, peak, low, high, grain):
        # Interpolate the measured speed profile. The envelope goes quiet
        # while a part is stationary, including between consecutive axes.
        first, last = self.span(part, axis)
        v = self.tracks[part][first:last+1, axis]
        velocity = np.abs(np.gradient(v))
        velocity[[0, -1]] = 0
        n = STEP * (last-first)
        env = np.interp(np.arange(n) / STEP, np.arange(len(v)), velocity)
        env = (env / top(env)) ** 1.55
        # Use two independent textures for displaced air and sliding contact.
        air = band(self.rand.normal(size=n), low, high)
        brush = band(self.rand.normal(size=n), high*.94, high*2.45)
        knots = max(5, round(n / RATE * 31))
        rough = np.interp(np.arange(n), np.linspace(0, n, knots),
                          self.rand.lognormal(0, .32, knots))
        sound = air/top(air) + grain*brush/top(brush)*rough
        self.place(first*STEP, sound*env, peak, x)

    def touch(self, pos, x, gain, kind):
        # Inharmonic surface modes, broad contact and a slower damped support.
        # Entries are (Hz, amplitude, 1/e decay seconds).
        modes = {
            "pad": [(112, .63, .023), (239, .28, .013), (438, .12, .008)],
            "case": [(135, .62, .027), (224, .33, .025), (389, .26, .013),
                     (746, .18, .011), (1526, .10, .006)],
            "steel": [(202, .34, .022), (483, .31, .016), (891, .21, .014),
                      (1732, .20, .024), (3115, .12, .021), (4591, .07, .012)],
            "vessel": [(319, .28, .015), (1136, .23, .037), (1827, .18, .047),
                       (2752, .13, .055), (4106, .07, .031), (6139, .04, .016)],
            "latch": [(161, .62, .022), (354, .39, .016), (721, .32, .012),
                      (1295, .18, .011), (2187, .12, .017), (3804, .07, .017)],
        }[kind]
        lo, hi, attack, dust = {
            "pad": (80, 680, .0018, .36), "case": (180, 1760, .001, .41),
            "steel": (650, 5700, .00034, .51), "vessel": (430, 4430, .00057, .32),
            "latch": (290, 3100, .00054, .55),
        }[kind]
        t = np.arange(round(.365*RATE)) / RATE
        y = np.zeros_like(t)
        scale = (1 if kind == "latch" else self.body)*self.rand.uniform(.963, 1.043)
        for freq, amp, tau in modes:
            frequency = freq*scale*self.rand.uniform(.975, 1.025)
            angle = 2*np.pi*frequency*t
            env = np.exp(-t / (tau*self.rand.uniform(.89, 1.09)))
            # Slight splitting keeps the glass contact from whistling.
            y += amp*env*(.76*np.sin(angle)+.24*np.sin(angle*1.017))
        impulse = band(self.rand.normal(size=len(t)), lo, hi)
        y += dust*impulse/np.std(impulse)*np.exp(-t/(.004+attack*5))
        y *= -np.expm1(-t/attack)
        y[-480:] *= np.linspace(1, 0, 480)
        self.place(pos, y, gain, x)

    def stop(self, part, axis, x, name, layers):
        _, frame = self.span(part, axis)
        pos = frame*STEP
        self.cues.append(dict(label=name, part=part, axis="XYZR"[axis],
                              frame=frame+1, sample=pos, time_s=round(pos/RATE, 7)))
        for delay_ms, kind, gain in layers:
            self.touch(pos + round(delay_ms*RATE/1000), x, gain, kind)

    def render(self):
        m, x, w = self.metal, self.head, self.tank
        # Rear modules and shell. Keep these softer than the final bayonet.
        self.sweep("OD-H11", 1, 32, .045, 108, 477, .16)
        self.stop("OD-H01", 1, -12, "Carrier",
                  [(0, "pad", .38), (9.1, "steel", .115)])
        self.stop("OD-H11", 1, 30, "Pump mount",
                  [(0, "case", .31), (7.8, "pad", .28)])
        self.sweep("V2-C03", 1, 25, .081, 98, 403, .18)
        self.stop("V2-W03", 0, w, "Dock", [(0, "pad", .18)])
        self.stop("V2-C03", 1, 22, "Lower shell",
                  [(0, "case", .55), (11.8, "pad", .20)])
        panel_part = "V2-C13" if "V2-F01" in self.tracks else "V2-C16"
        self.stop(panel_part, 2, self.panel, "Service panel", [(0, "case", .22)])
        self.sweep("V2-C05", 1, x, .061, 129, 482, .17)
        self.stop("V2-C05", 1, x, "Arm",
                  [(0, "case", .49), (5.3, "steel", .23*m)])
        self.stop("OD-G01", 1, x, "Group",
                  [(0, "steel", .41), (6.7, "case", .44)])
        self.stop("V2-C11", 1, x, "Upper shell",
                  [(0, "case", .33), (8.3, "steel", .13*m)])
        # A soft seat precedes the bright edge of the empty vessel.
        self.sweep("V2-W02", 0, w-21, .056, 160, 650, .17)
        self.stop("V2-W02", 1, w, "Reservoir",
                  [(0, "pad", .423), (4.6, "vessel", .312)])
        self.stop("V2-W04", 1, w, "Lid",
                  [(0, "case", .24), (1.8, "vessel", .29), (7, "steel", .13*m)])
        self.sweep("V2-C21", 2, x, .086, 145, 810, .48)
        self.stop("V2-C21", 2, x, "Tray", [(0, "pad", .41)])
        self.stop("V2-C23", 1, x, "Grille",
                  [(0, "steel", .4), (11.2, "case", .20), (20.7, "steel", .089)])
        # The handle approaches in free air. Only the lift and turn make contact.
        self.sweep("OD-G10", 2, x-18, .047, 110, 560, .12)
        self.stop("OD-G10", 1, x, "Portafilter seat",
                  [(0, "steel", .47), (6.3, "latch", .39)])
        self.sweep("OD-G10", 3, x, .126, 210, 1030, .64)
        self.stop("OD-G10", 3, x, "Lock",
                  [(0, "latch", .88), (6.8, "steel", .35), (14.7, "pad", .48)])
        # A few damped near-field reflections. No ambient bed or long reverb.
        direct = self.track.copy()
        for delay, level in [(7.9, .086), (13.2, .049), (21.7, .034), (37.2, .017)]:
            offset = round(delay*RATE/1000)
            self.track[offset:] += level*direct[:-offset, ::-1]
        mix = band(self.track, 56, 10200)
        mix[MUTE-2400:MUTE] *= np.linspace(1, 0, 2400)[:, None]
        mix[MUTE:] = 0
        # One gain per design preserves transient shape and leaves codec headroom.
        mix *= min(10**(-36.9/20)/np.sqrt(np.mean(mix*mix)), 10**(-8.4/20)/top(mix))
        return mix


def write_master(file, mix):
    q = np.ascontiguousarray(np.rint(mix*2**23), dtype="<i4")
    if top(q) >= 2**23:
        raise ValueError("PCM clipping")
    with wave.open(str(file), "wb") as f:
        f.setparams((2, 3, RATE, LENGTH, "NONE", "not compressed"))
        f.writeframes(q.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


def verify(file):
    with wave.open(str(file), "rb") as f:
        if f.getparams()[:4] != (2, 3, RATE, LENGTH):
            raise ValueError("Unexpected WAV parameters")
        payload = f.readframes(LENGTH)
    b = np.frombuffer(payload, np.uint8).reshape(-1, 3).astype(np.int32)
    pcm = (b[:, 0] | b[:, 1]<<8 | b[:, 2]<<16)
    pcm = ((pcm<<8)>>8).reshape(-1, 2)
    clipped = int(np.count_nonzero((pcm >= 8388607) | (pcm <= -8388608)))
    end = int(np.flatnonzero(pcm.any(axis=1))[-1])+1
    if clipped or end > MUTE or np.any(pcm[:480]):
        raise ValueError("Clipping, edge discontinuity or insufficient tail")
    y = pcm / 2**23
    up = signal.resample_poly(y, 4, 1, axis=0)
    if top(up) >= 1:
        raise ValueError("Intersample overload")
    return dict(frames=LENGTH, seconds=LENGTH/RATE, channels=2, rate_hz=RATE,
                bits=24, sample_peak_dbfs=db(top(y)), peak_4x_dbfs=db(top(up)),
                rms_dbfs=db(np.sqrt(np.mean(y*y))), clipped_samples=clipped,
                last_nonzero_frame_exclusive=end, silent_tail_s=round((LENGTH-end)/RATE, 6),
                silent_final_1_5_s=bool(not pcm[MUTE:].any()),
                stereo_correlation=round(float(np.corrcoef(y.T)[0, 1]), 4),
                wav_sha256=sha(file.read_bytes()))


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths", type=Path, default=here.parent/"paths")
    parser.add_argument("--out", type=Path, default=here)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {}
    for code in VOICES:
        raw = (args.paths/(code+".json")).read_bytes()
        engine = Foley(code, json.loads(raw))
        file = args.out/(code+".wav")
        write_master(file, engine.render())
        stats = verify(file)
        print(code, stats)
        report[code] = dict(path_sha256=sha(raw), fps=FPS, cues=engine.cues, audio=stats)
    (args.out/"sound_checks.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()

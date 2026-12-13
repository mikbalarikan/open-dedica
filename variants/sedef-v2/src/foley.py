"""Synthesize the six-second Open Dedica assembly soundtrack.

Run `python foley.py output.wav` with NumPy and SciPy. The stereo, 48 kHz
PCM file starts at the first video frame and spans exactly 144 frames at
24 fps. All sounds are generated here, with no samples or external assets.
Times below are in seconds from the beginning of the shot.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile


RATE = 48_000
LENGTH = RATE * 144 // 24
TAU = 2 * np.pi


def timeline(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def synthesize():
    rng = np.random.default_rng(4256)
    mix = np.zeros((LENGTH, 2))

    def air(t, low, high):
        sos = signal.butter(2, (low, high), 'bandpass', fs=RATE, output='sos')
        filtered = signal.sosfilt(sos, rng.standard_normal(len(t) + 2048))[2048:]
        return filtered / np.std(filtered)

    def add(start, mono, pan=0):
        # Equal power panning. Keep the lower register near the centre.
        i = round(start * RATE)
        angle = (np.asarray(pan) + 1) * np.pi / 4
        sample = np.column_stack((np.cos(angle) * mono, np.sin(angle) * mono))
        mix[i:i + len(mono)] += sample[:LENGTH - i]

    # Quiet, slightly detuned D/A foundation. A little higher harmonic motion
    # gives the room a presence on small speakers as well as headphones.
    t = timeline(6)
    breath = smooth(t / 0.68) * smooth((5.9 - t) / 1.42)
    for frequency, level, pan in [(73.416, .047, 0), (110, .026, 0),
                                  (146.83, .016, -.2), (220, .008, .3)]:
        phase = TAU * frequency * t + .24 * np.sin(TAU * .19 * t + pan)
        add(0, level * breath * np.sin(phase + frequency), pan)
    for side in (-.62, .62):
        add(0, .007 * breath * air(t, 115, 310), side)

    def sweep(end, length, amplitude, pan):
        # A moving part sheds a soft, dark rush and a shorter, brighter edge.
        t = timeline(length)
        u = t / length
        rise = smooth(u / .84) * smooth((1 - u) / .24)
        rush = air(t, 110, 410) * rise
        rush += air(t, 520, 1950) * .32 * rise**2
        add(end - length, amplitude * rush, pan * (1 - u) * 1.5)

    def seat(at, level, pitch, metal, pan):
        # Short body impulse with a falling pitch. Each material also has a
        # different inharmonic ring and contact transient.
        t = timeline(.76)
        phase = TAU * pitch * (t + .0048 * (1 - np.exp(-t / .009)))
        hit = .67 * np.sin(phase) * np.exp(-t / .042)
        hit += .31 * np.sin(phase * 2.34) * np.exp(-t / .021)
        hit += .22 * air(t, 240, 960) * np.exp(-t / .018)
        hit += (.14 + .12 * metal) * air(t, 1300, 4800) * np.exp(-t / .005)
        for ratio, gain, decay in [(5.62, .19, .037), (8.47, .12, .054),
                                   (13.24, .072, .046), (18.9, .052, .029)]:
            ring = np.sin(TAU * pitch * ratio * t)
            hit += gain * ring * np.exp(-t / (decay * (.32 + metal * 1.78)))
        add(at, level * hit * smooth(t / .0011), pan)

    # Contact, approach duration, sweep gain, strike gain, Hz, metal, pan.
    events = [
        (1.20, 1.11, .036, .41,  91, .24, -.10),  # lower plinth
        (1.95,  .71, .030, .32, 123, .13,  .19),  # column
        (2.65,  .65, .034, .40, 111, .52, -.12),  # brew head
        (3.20,  .49, .018, .22, 182, .58,  .10),  # lid
        (3.55,  .34, .016, .23, 212, .91, -.21),  # tray
        (3.96,  .36, .017, .31, 168, .86, -.13),  # portafilter up
        (4.55,  .40, .013, .46, 135, .37,  .06),  # wood and steel lock
    ]
    for at, duration, gain, *strike in events:
        sweep(at, duration, gain, strike[-1])
        seat(at, *strike)

    # Secondary contacts remain much quieter than the first impact.
    seat(3.581, .081, 247, .89, -.10)
    seat(4.572, .13, 224, .18, .08)
    t = timeline(.435)
    u = t / t[-1]
    friction = .014 * air(t, 420, 940) + .005 * air(t, 1200, 3800)
    add(4.115, friction * np.sin(np.pi * u)**.7, -.24 + .39 * u)

    # A pair of felt-softened chimes as the indicator comes on.
    for at, hz, gain, pan in [(4.85, 587.33, .113, -.16),
                              (5.12, 880.00, .079,  .16)]:
        t = timeline(6 - at)
        tone = np.zeros_like(t)
        for ratio, amplitude, decay in [(1, 1, .30), (1.0026, .38, .25),
                                        (2.012, .17, .14), (3.89, .049, .086)]:
            tone += amplitude * np.sin(TAU * hz * ratio * t) * np.exp(-t / decay)
        add(at, gain * tone * smooth(t / .010), pan)

    # A small diffuse room with separate early reflections on each side.
    dry = mix.mean(axis=1)
    t = timeline(.42)
    for ch, delay in enumerate([.016, .023]):
        room = air(t, 270, 5500) * smooth((t - .024) / .016) * np.exp(-t / .084)
        room *= .16 / np.linalg.norm(room)
        room[round(RATE * delay)] += .094
        mix[:, ch] += signal.fftconvolve(dry, room)[:LENGTH]

    mix = signal.sosfilt(signal.butter(2, 33, 'highpass', fs=RATE, output='sos'),
                          mix, axis=0)
    t = timeline(6)
    mix *= (smooth(t / .10) * smooth((6 - t) / .34))[:, None]
    peak = np.max(np.abs(signal.resample_poly(mix, 4, 1, axis=0)))
    mix *= 10**(-2.0 / 20) / peak
    dither = rng.random(mix.shape) - rng.random(mix.shape)
    pcm = np.rint(32767 * mix + dither).astype(np.int16)
    pcm[[0, -1]] = 0
    return pcm


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    wavfile.write(args.output, RATE, synthesize())

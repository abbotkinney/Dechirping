#!/usr/bin/env python3
"""Decode the reversible hymn acoustic beacon from 16-bit PCM WAV.

Usage:
  python decode_wav.py capture.wav
  python decode_wav.py capture.wav --audible

This decodes the two-tone preamble and 16 MFSK symbols. It is an acoustic
audio decoder, not a BLE/LoRa RF decoder.
"""
import argparse
import math
import wave
from array import array

PROFILES = {
    "ultrasonic": {"sync": (17200.0, 19000.0),
                   "tones": {1:17600.,2:17800.,3:18000.,4:18200.,5:18400.,6:18600.,7:18800.},
                   "duration": 0.12},
    "audible": {"sync": (220.0, 523.25),
                "tones": {1:261.63,2:293.66,3:329.63,4:349.23,5:392.,6:440.,7:493.88},
                "duration": 0.25},
}
SQUARE = [96,11,89,68,88,69,91,16,61,86,18,99,19,98,66,81]
STROBO = {"0":"0","1":"1","6":"9","8":"8","9":"6"}

def rotate180_number(n):
    return int("".join(STROBO[c] for c in reversed(f"{n:02d}")))

LUT = [(((n % 7) + 1) << 4) | ((rotate180_number(n) % 7) + 1) for n in SQUARE]
EXPECTED_FWD = [v >> 4 for v in LUT]
EXPECTED_REV = [v & 15 for v in reversed(LUT)]

def power(samples, sr, hz):
    n = len(samples)
    if not n:
        return 0.0
    # Goertzel at the nearest DFT bin; remove DC first.
    mean = sum(samples) / n
    k = int(0.5 + n * hz / sr)
    omega = 2.0 * math.pi * k / n
    coeff = 2.0 * math.cos(omega)
    s1 = s2 = 0.0
    for value in samples:
        x = value - mean
        s = x + coeff * s1 - s2
        s2, s1 = s1, s
    return max(0.0, s2*s2 + s1*s1 - coeff*s1*s2)

def read_wav(path):
    with wave.open(path, "rb") as wf:
        channels, width, sr = wf.getnchannels(), wf.getsampwidth(), wf.getframerate()
        frames = wf.getnframes()
        raw = wf.readframes(frames)
    if width != 2:
        raise ValueError(f"Expected 16-bit PCM WAV; got {width*8}-bit")
    if channels not in (1, 2):
        raise ValueError(f"Expected mono or stereo WAV; got {channels} channels")
    vals = array("h"); vals.frombytes(raw)
    if __import__("sys").byteorder != "little":
        vals.byteswap()
    if channels == 2:
        vals = array("h", ((vals[i] + vals[i+1]) // 2 for i in range(0, len(vals), 2)))
    return list(vals), sr

def decode(path, mode):
    pcm, sr = read_wav(path)
    cfg = PROFILES[mode]
    win = round(sr * cfg["duration"])
    if len(pcm) < 18 * win:
        raise ValueError("Recording is too short for preamble plus 16 symbols.")
    # Scan in 2 ms increments. Score both sync tones against all data tones,
    # then require a minimum contrast to avoid treating arbitrary noise as sync.
    step = max(1, round(sr * 0.002))
    best = None
    competitors = tuple(cfg["tones"].values())
    for pos in range(0, len(pcm) - 18*win + 1, step):
        a, b = pcm[pos:pos+win], pcm[pos+win:pos+2*win]
        a_target, b_target = power(a,sr,cfg["sync"][0]), power(b,sr,cfg["sync"][1])
        a_other = max([power(a,sr,f) for f in (cfg["sync"][1],)+competitors])
        b_other = max([power(b,sr,f) for f in (cfg["sync"][0],)+competitors])
        score = min(a_target/(a_other+1), b_target/(b_other+1))
        if best is None or score > best[0]:
            best = (score, pos)
    score, preamble = best
    if score < 1.15:
        raise ValueError(f"No convincing sync preamble found (contrast {score:.2f}).")
    start = preamble + 2*win
    decoded=[]
    for i in range(16):
        chunk=pcm[start+i*win:start+(i+1)*win]
        if len(chunk) != win:
            raise ValueError("Incomplete payload.")
        energies={d:power(chunk,sr,f) for d,f in cfg["tones"].items()}
        decoded.append(max(energies,key=energies.get))
    orientation = "forward" if decoded == EXPECTED_FWD else "180-degree reverse" if decoded == EXPECTED_REV else "unmatched"
    print(f"Sample rate: {sr} Hz")
    print(f"Preamble starts: {preamble/sr:.3f} s")
    print(f"Sync contrast: {score:.2f}")
    print(f"Decoded degrees: {decoded}")
    print(f"Expected forward: {EXPECTED_FWD}")
    print(f"Expected reverse: {EXPECTED_REV}")
    print(f"Orientation: {orientation}")
    print("Packed LUT:", " ".join(f"{v:02X}" for v in LUT))

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("wav_file")
    ap.add_argument("--audible", action="store_true")
    args=ap.parse_args()
    decode(args.wav_file, "audible" if args.audible else "ultrasonic")

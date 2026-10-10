"""A figure's sound: samples from a run written as a WAV file with the standard library's wave.

A run's signal (a displacement, a pressure) is scaled to the 16-bit range by its own largest
value, so the file's loudness says nothing absolute; the figure's text gives the amplitude.
"""

import struct
import wave
from pathlib import Path

RATE = 44100  # samples per second


def write_wav(path, samples, rate=RATE):
    """Write `samples` (floats, any scale) as 16-bit mono PCM at `rate`, peak at 0.9 of full scale."""
    peak = max((abs(s) for s in samples), default=0.0) or 1.0
    frames = b"".join(struct.pack("<h", round(32767 * 0.9 * s / peak)) for s in samples)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(frames)
    return path

"""Check a re-export against the same mix, allowing codec padding at the end."""
from pathlib import Path
import argparse
import subprocess
import sys

import numpy as np
from scipy import signal

RATE = 48000


def mono(path):
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-map', '0:a:0',
        '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'
    ])
    return np.frombuffer(raw, dtype='<f4')


def offset(reference, candidate):
    count = min(len(reference), len(candidate))
    if count < RATE // 2:
        raise ValueError('Need at least half a second of usable audio')
    x, y = reference[:count].astype('f'), candidate[:count].astype('f')
    x -= np.mean(x)
    y -= np.mean(y)
    if min(x.std(), y.std()) < 1.e-5:
        raise ValueError('Silent window, choose a longer excerpt or a different mix')
    lags = signal.correlate(y, x, mode='full', method='fft')
    limit = min(count//3, RATE//2)
    peak = int(lags[count-1-limit:count+limit].argmax())-limit
    if peak < 0:
        x, y = x[-peak:], y[:peak]
    elif peak > 0:
        x, y = x[:-peak], y[peak:]
    score = float((x*y).sum() / np.sqrt((x*x).sum() * (y*y).sum()))
    return peak, score


def check(first, second, tolerance):
    a, b = mono(first), mono(second)
    n = min(len(a), len(b))
    windows = [('full', 0, n)]
    if n > 6*RATE:
        windows += [('start', 0, n//3), ('middle', n//3, 2*n//3), ('end', 2*n//3, n)]
    ok = abs(len(a)-len(b)) <= 2048
    print('Decoded lengths', len(a), len(b), 'samples at 48 kHz')
    for label, start, stop in windows:
        try:
            lag, score = offset(a[start:stop], b[start:stop])
        except ValueError as error:
            print(label, str(error))
            ok = False
            continue
        print(f'{label:>6} {lag:+d} samples  {1000*lag/RATE:+.3f} ms  correlation {score:.5f}')
        ok &= abs(lag) <= tolerance and score >= .95
    return ok


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--tolerance', type=int, default=0, help='Allowed timing difference in samples')
    args = parser.parse_args()
    sys.exit(0 if check(args.reference, args.candidate, args.tolerance) else 1)

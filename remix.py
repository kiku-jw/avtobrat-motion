"""Rebuild the original recorded sound design with a separately licensed local score."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

from restore import ROOT


def remix(k, song):
    spec = json.loads((ROOT / 'references' / f'{k}.json').read_text())['music']
    if not song.is_file() or hashlib.sha256(song.read_bytes()).hexdigest() != spec['sha256']:
        raise SystemExit(f'Expected {spec["title"]} by {spec["artist"]} ({spec["sha256"]}). See {spec["source"]}')
    src = ROOT/'src'
    out = ROOT/'out'
    out.mkdir(exist_ok=True)
    if not (ROOT/'sound'/f'{k}-objects.wav').is_file() or (k == 'B' and not (ROOT/'stage/ice/blocks.npy').exists()):
        raise SystemExit('Run python restore.py audio scene first')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        base = Path(tmp)
        for directory in ['tests', 'sound', 'library/music', 'stage/library/music']:
            (base/directory).mkdir(parents=True, exist_ok=True)
        for folder in ['library/fx', 'stage/library/fx', 'stage/ice']:
            if (ROOT/folder).is_dir():
                (base/folder).symlink_to(ROOT/folder, target_is_directory=True)
        (base/spec['path']).symlink_to(song)
        args = ['car_audio.py', '677:A'] if k == 'A' else ['wheels_audio.py', 'B']
        env = dict(os.environ, OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1', STEM='1')
        sp.run([sys.executable, str(src/args[0]), args[1]], env=env, cwd=base, check=True)
        for p in (base/'sound').iterdir():
            shutil.move(p, out / ('remix-' + p.name))
    print('Mix:', out / f'remix-{k}.wav')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('film', choices=['A', 'B'])
    p.add_argument('score', type=Path)
    args = p.parse_args()
    remix(args.film, args.score.resolve())

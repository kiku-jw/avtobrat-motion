"""Render a span into local overrides without changing the approved offline plates."""
import argparse
import os
from pathlib import Path
import shlex
import subprocess as sp
import sys
import tempfile

from restore import ROOT

# Those frames were revised after the original two-film render.
REGIONS = {'A': [(0, 12, True), (12, 647, False), (647, 759, True), (759, 810, False),
                 (810, 900, True)], 'B': [(0, 900, False)]}


def build():
    config = shlex.split(sp.check_output(['pkg-config', '--cflags', '--libs', 'libpng'], text=True))
    sp.run(['clang++', '-std=c++20', '-fobjc-arc', '-Wno-deprecated-declarations', '-O3',
            'src/runner.mm', *config, '-framework', 'Foundation', '-framework', 'Metal',
            '-o', 'builds/trace'], check=True)


def render(k, start, end, draft):
    if not 0 <= start < end <= 900:
        raise ValueError('Expected 0 <= first < end <= 900')
    os.chdir(ROOT)
    if not Path('stage/atlas.gray').exists():
        raise SystemExit('Restore the 3D bundle first with python restore.py scene')
    Path('builds').mkdir(exist_ok=True)
    build()
    out = ROOT / ('out/draft' if draft else 'overrides') / k
    out.mkdir(parents=True, exist_ok=True)
    for lo, hi, retake in REGIONS[k]:
        first, stop = max(start, lo), min(end, hi)
        if first >= stop:
            continue
        src = Path('src/pickups' if retake else 'src')
        shader = 'ice' if k == 'B' else 'opto'
        env = {key: value for key, value in os.environ.items()
               if key not in ('RESUME', 'LITE', 'N', 'FROST', 'PYTHONPATH')}
        env.update(W='432' if draft else '1080', LIGHT_MAP='library/light/auto.raw',
                   OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
        if k == 'B':
            env['FROST'] = '1'
        if draft:
            env['LITE'] = '1'
        sp.run([sys.executable, str(src/'assemble.py'), shader], env=env, check=True)
        # Resolve the pickup camera before the common code that provides unmodified modules.
        with tempfile.TemporaryDirectory(prefix='take-', dir='renders') as temp:
            queue = Path(temp) / 'queue.lst'
            run = ('import runpy, sys; sys.path[:0]=["src/pickups","src"]' if retake
                   else 'import runpy, sys; sys.path[:0]=["src"]')
            sp.run([sys.executable, '-c', run + ';runpy.run_path("src/shoot.py",run_name="__main__")',
                    k, Path(temp).name, str(queue), str(first), str(stop)], env=env, check=True)
            sp.run(['builds/trace', f'builds/{shader}.metal', str(queue)], env=env, check=True)
            for frame in range(first, stop):
                file = Path(temp)/f'{frame:04d}.png'
                if file.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n':
                    raise RuntimeError(file)
                os.replace(file, out/file.name)
    print(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('film', choices=['A', 'B'])
    p.add_argument('first', type=int)
    p.add_argument('stop', nargs='?', type=int, help='Exclusive. Omit for a single frame')
    p.add_argument('--draft', action='store_true', help='Preview only, 432×540, no override')
    args = p.parse_args()
    (ROOT/'renders').mkdir(exist_ok=True)
    render(args.film, args.first, args.first+1 if args.stop is None else args.stop, args.draft)

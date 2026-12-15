"""Check the approved edit without writing frames or modifying the user's titles."""
import json
import os
import subprocess as sp

import numpy as np
from restore import ROOT, MASTER, PARTS, install
from edit import composite, streams
from lettering import TITLES


def audio_hash(path):
    return sp.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(path), '-map', '0:a:0',
                            '-c:a', 'copy', '-f', 'hash', '-hash', 'sha256', '-']).decode().strip()


def validate(k, full=False):
    os.chdir(ROOT)
    for name in PARTS[k]:
        install(name, None, True)
    ref = ROOT/'masters'/MASTER[k]
    v, a = streams(ref)
    assert (v['width'], v['height'], v['nb_frames'], v['avg_frame_rate'], v['color_space']) == (
        1080, 1350, '900', '30/1', 'bt709')
    assert (a['sample_rate'], a['channels'], a['duration_ts']) == ('48000', 2, 1440000)
    events = json.loads((ROOT/'references'/f'{k}.json').read_text(encoding='utf-8'))['events']
    assert len(events) == (77 if k == 'A' else 110)
    # Exercise the real edit path. Price B has two separate on-screen appearances.
    prices = [710] if k == 'A' else [540, 772]
    for f in prices:
        [(idx, before)] = list(composite(k, 'master', f))
        value = TITLES[k]['price']
        try:
            TITLES[k]['price'] = '99 999'
            [(idx, after)] = list(composite(k, 'master', f))
        finally:
            TITLES[k]['price'] = value
        changed = np.any(before[:, :, :3] != after[:, :, :3], axis=-1)
        assert changed.sum() > 3000, (k, f, changed.sum())
        print(k, f, 'price edit:', int(changed.sum()), 'pixels changed')
    for f in ([0, 12, 646, 647, 758, 759, 809, 810, 899] if k == 'A' else [0, 410, 899]):
        [(idx, im)] = list(composite(k, 'master', f))
        assert idx == f and im.shape == (1350, 1080, 4) and im[:, :, :3].std() > 4, (k, f)
    if full:
        candidate = ROOT/'out'/f'{k}-master.mp4'
        v2, a2 = streams(candidate)
        for x, y in [(v, v2), (a, a2)]:
            for field in ('codec_name', 'duration_ts', 'start_time', 'time_base', 'nb_frames', 'width',
                          'height', 'color_space', 'color_transfer', 'color_primaries', 'sample_rate'):
                assert x.get(field) == y.get(field), field
        assert audio_hash(ref) == audio_hash(candidate)
        result = sp.run(['ffmpeg', '-v', 'info', '-nostdin', '-threads', '2', '-i', str(ref), '-threads', '2',
                         '-i', str(candidate), '-filter_complex_threads', '1', '-filter_complex', '[0:v][1:v]psnr',
                         '-an', '-f', 'null', '-'], capture_output=True, check=True, text=True)
        score = next(line for line in result.stderr.splitlines() if 'PSNR ' in line)
        print(score)
        assert float(score.split('average:')[1].split()[0]) >= 48
    print(k, 'OK')


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('films', choices=['A', 'B'], nargs='+')
    p.add_argument('--full', action='store_true', help='Also compare freshly rebuilt, unmodified masters')
    args = p.parse_args()
    for film in args.films:
        validate(film, args.full)

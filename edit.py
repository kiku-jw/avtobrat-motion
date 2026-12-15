"""Composite either spot from the approved clean plates and editable titles."""
import argparse
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

from restore import ROOT, MASTER

sys.path.insert(0, str(ROOT / 'src'))
import cv2 as cv
import numpy as np
from PIL import Image
from composite import RANGES, flags, framebuf, frames, paintframe, retouched
from lettering import cardA, cardB

INPUT = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba',
         '-s', '1080x1350', '-framerate', '30', '-i', 'pipe:0']
SCALE = 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
COLOR = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
         '-color_range', 'tv', '-movflags', '+faststart+write_colr']


def picture(k, only=None):
    """Prefer a deliberate local override, then V5 pickups, then the original plate."""
    if only is None:
        seq = retouched() if k == 'A' else frames(k, fmt='rgba')
    elif k == 'A' and any(a <= only < b for a, b in RANGES):
        seq = [(only, None)]
    else:
        seq = frames(k, [only], fmt='rgba')
    for f, im in seq:
        override = ROOT / 'overrides' / k / f'{f:04d}.png'
        if im is None or override.exists():
            src = override if override.exists() else ROOT / 'renders/pickups' / override.name
            im = cv.imread(str(src), cv.IMREAD_UNCHANGED)
            if im is None or im.shape[:2] != (1350, 1080) or im.dtype != np.uint8:
                raise ValueError(f'Expected a 1080 by 1350 PNG at {src}')
            im = cv.cvtColor(im, cv.COLOR_BGRA2RGBA if im.shape[2] == 4 else cv.COLOR_BGR2RGBA)
        yield f, im


def title_layer(k, f, surface, canvas, pixels):
    """Return straight alpha for an independent title track, including shadows and gradients."""
    draw = cardA if k == 'A' else cardB
    acc = np.zeros_like(pixels, dtype=np.uint16)
    for j in range(3):
        canvas.clear(0)
        draw(canvas, f + ((j + .5) / 3 - .5) * .363)
        surface.flushAndSubmit()
        cv.add(acc, pixels, dst=acc, dtype=cv.CV_16U)
    return cv.cvtColor(cv.convertScaleAbs(acc, alpha=1/3), cv.COLOR_mRGBA2RGBA)


def composite(k, mode, only=None):
    buf = framebuf(1080)
    if mode == 'titles':
        for f in range(900) if only is None else [only]:
            yield f, title_layer(k, f, *buf)
        return
    for f, im in picture(k, only):
        yield f, im if mode == 'clean' else paintframe(k, f, im, *buf)


def streams(path):
    return json.loads(sp.check_output(['ffprobe', '-v', 'error', '-of', 'json',
                                      '-show_streams', str(path)]))['streams']


def mux(video, audio, dest, original):
    args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(video), '-i', str(audio),
            '-map', '0:v:0', '-map', '1:a:0', '-map_metadata', '1' if original else '-1',
            '-c:v', 'copy', '-t', '30.000', '-video_track_timescale', '30000',
            '-bsf:v', 'h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
            *COLOR, '-metadata:s:v:0', 'language=ukr', '-metadata:s:a:0', 'language=zxx']
    if original or audio.suffix.lower() == '.m4a':
        args += ['-c:a', 'copy']
    else:
        args += ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-ac', '2']
    sp.run([*args, str(dest)], check=True)
    v, a = streams(dest)
    if (v['nb_frames'], v['width'], v['height'], v['avg_frame_rate'], v['duration_ts'],
        v['color_space'], a['sample_rate'], a['channels'], a['duration_ts'], a['start_time']) != (
        '900', 1080, 1350, '30/1', 900000, 'bt709', '48000', 2, 1440000, '0.000000'):
        raise RuntimeError('Expected exactly 30 seconds, 30 fps and 48 kHz stereo. Check your audio duration.')


def render(k, mode, only=None, audio=None, directory=ROOT/'out'):
    os.chdir(ROOT)
    directory = Path(directory).resolve()
    directory.mkdir(exist_ok=True, parents=True)
    if only is not None:
        if not 0 <= only < 900:
            raise ValueError('Use a frame number from 0 to 899')
        path = directory / f'{k}-{mode}-{only:04d}.png'
        [(index, rgba)] = list(composite(k, mode, only))
        Image.fromarray(rgba).save(path, compress_level=3)
        print(path)
        return path
    ext = '.mov' if mode == 'titles' else '.mp4'
    output = directory / (f'{k}-{mode}' + ext)
    original = audio is None
    if mode != 'titles':
        audio = audio or ROOT / 'masters' / MASTER[k]
        if not audio.is_file():
            raise SystemExit(f'Missing {audio}. Run python restore.py {k}')
    with tempfile.TemporaryDirectory(dir=directory) as d:
        picture_path = Path(d) / ('video' + ext)
        if mode == 'titles':
            args = ['-an', '-c:v', 'qtrle', '-pix_fmt', 'argb', '-threads', '2', '-video_track_timescale', '30000']
        else:
            args = ['-filter_threads', '2', '-vf', SCALE]
            args += (flags(18.15, '4700k', '7700k', 3) if mode == 'mobile'
                     else flags(13, '20500k', '30500k', 4))
        with sp.Popen([*INPUT, *args, str(picture_path)], stdin=sp.PIPE) as proc:
            count = 0
            try:
                for f, im in composite(k, mode):
                    if count != f:
                        raise RuntimeError(f'Out of sequence at {f}')
                    proc.stdin.write(memoryview(im))
                    count += 1
                    if count % 150 == 0:
                        print(k, mode, count, '/ 900', flush=True)
            finally:
                proc.stdin.close()
            if proc.wait() or count != 900:
                raise RuntimeError(f'Encoder stopped after {count} frames')
        if streams(picture_path)[0]['nb_frames'] != '900':
            raise RuntimeError('Incomplete output')
        final = picture_path
        if mode != 'titles':
            final = Path(d) / 'final.mp4'
            mux(picture_path, audio, final, original)
        os.replace(final, output)
    print(output, flush=True)
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film', choices=['A', 'B'])
    parser.add_argument('--mode', choices=['master', 'clean', 'titles', 'mobile'], default='master')
    parser.add_argument('--frame', type=int, help='Export one PNG (0–899)')
    parser.add_argument('--audio', type=Path, help='Replacement stereo WAV or M4A (30 s, 48 kHz)')
    args = parser.parse_args()
    render(args.film, args.mode, args.frame, args.audio.resolve() if args.audio else None)

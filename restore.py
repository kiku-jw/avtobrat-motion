"""Fetch and verify a selection of the locked media. Requires Python 3.12+ and gh."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import json
import os
import shutil
import subprocess as sp
import zipfile

ROOT = Path(__file__).resolve().parent
REPO = 'kiku-jw/avtobrat-motion'
TAG = 'media-v1'
MASTER = {'A': '01-BMW-1M-v5.mp4', 'B': '02-Winter-R16-v4.mp4'}
PARTS = {k: [MASTER[k], f'picture-{k}.zip'] for k in MASTER}
PARTS.update(scene=['geometry.zip'], audio=['foley.zip'],
             blender=['Blender-BMW-1M.zip', 'Blender-Winter-R16.zip'])
MANIFEST = json.loads((ROOT / 'references/media.json').read_text(encoding='utf-8'))


def matches(path, spec):
    if not path.is_file() or path.stat().st_size != spec['size']:
        return False
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest() == spec['sha256']


def destination(rel):
    path = ROOT / rel
    if Path(rel).is_absolute() or '..' in Path(rel).parts or not path.resolve().is_relative_to(ROOT):
        raise ValueError(f'Unsafe destination {rel}')
    if path.is_symlink() or any((ROOT / p).is_symlink() for p in path.relative_to(ROOT).parents):
        raise ValueError(f'Symlink in media path {rel}')
    return path


def install(name, local, verify_only):
    spec = MANIFEST[name]
    items = spec['members'] if 'members' in spec else {spec['target']: spec}
    pending = []
    for rel, record in items.items():
        path = destination(rel)
        if matches(path, record):
            continue
        if path.exists():
            raise SystemExit(f'Changed file kept intact: {rel}. Move it aside before restoring.')
        if verify_only:
            raise SystemExit(f'Missing file: {rel}')
        pending.append(rel)
    if pending:
        with TemporaryDirectory(prefix='restore-', dir=ROOT) as temp:
            folder = Path(temp)
            if local is None:
                print(f'Downloading {name} from {REPO} ({spec["size"]/1e6:.1f} MB)', flush=True)
                sp.run(['gh', 'release', 'download', TAG, '--repo', REPO, '--pattern', name,
                        '--dir', str(folder)], check=True)
            asset = (local or folder) / name
            if not matches(asset, spec):
                raise SystemExit(f'Unverified download: {asset}')
            with (zipfile.ZipFile(asset) if 'members' in spec else asset.open('rb')) as source:
                # A standalone Blender ZIP opens with its project folder at the
                # top level. Only a source checkout places it under montage/.
                prefix = spec.get('install_dir', '.')
                member = {rel: Path(rel).relative_to(prefix).as_posix() for rel in items}
                if 'members' in spec and sorted(source.namelist()) != sorted(member.values()):
                    raise SystemExit(f'Unexpected member in {name}')
                for rel in pending:
                    path = destination(rel)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    scratch = folder / 'entry.tmp'
                    with scratch.open('xb') as dest:
                        if 'members' in spec:
                            with source.open(member[rel]) as stream:
                                shutil.copyfileobj(stream, dest, 1024 * 1024)
                        else:
                            shutil.copyfileobj(source, dest, 1024 * 1024)
                    if not matches(scratch, items[rel]):
                        raise SystemExit(f'Invalid content for {rel}')
                    # Atomically publish only a new path. Refuse even concurrent replacements.
                    os.link(scratch, path)
                    scratch.unlink()
    print(f'{name}: {len(items)} files OK ({len(pending)} restored)', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('parts', nargs='+', choices=[*PARTS, 'all'])
    p.add_argument('--from-dir', type=Path, help='Use already downloaded release assets')
    p.add_argument('--check', action='store_true', help='Read-only verification, no downloads')
    args = p.parse_args()
    parts = list(PARTS) if 'all' in args.parts else args.parts
    for part in dict.fromkeys(parts):
        for filename in PARTS[part]:
            install(filename, args.from_dir, args.check)

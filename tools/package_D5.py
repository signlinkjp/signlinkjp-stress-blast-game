"""Split the package into standalone part ZIPs of at most PART_MB each.

Every part extracts into the same parent directory, so unzipping all of them restores
Cosmic_Release_No001D5/ exactly. Part 1 also carries PACKAGE_PARTS.txt, the map of
which part holds which file.

Usage: python3 tools/package_D5.py [--dest DIR] [--verify]
"""
from pathlib import Path
import hashlib, json, sys, zipfile, tempfile, shutil

ROOT = Path(__file__).resolve().parents[1]
NAME = ROOT.name
PART_LIMIT = 17_500_000          # uncompressed bytes per part (ZIP stays under 18MB)
DEST = Path('/workspace/downloads')

argv = sys.argv[1:]
if '--dest' in argv:
    DEST = Path(argv[argv.index('--dest') + 1])

PRIORITY = ['STATUS.md', 'HANDOFF.md', 'README.md', 'DEVICE_QA.md', 'PACKAGE_SHA256.json', 'requirements-dev.txt']


def files():
    out = []
    for p in sorted(ROOT.rglob('*')):
        if p.is_dir():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith('PACKAGE_PARTS'):
            continue
        out.append((rel, p.stat().st_size))
    # docs first, then the rest in path order with the big asset tree last
    def key(item):
        rel = item[0]
        if rel in PRIORITY:
            return (0, PRIORITY.index(rel), rel)
        if rel.startswith('assets/'):
            return (3, 0, rel)
        return (1, 0, rel)
    return sorted(out, key=key)


def split(items):
    parts, cur, size = [], [], 0
    for rel, n in items:
        if cur and size + n > PART_LIMIT:
            parts.append(cur); cur, size = [], 0
        cur.append(rel); size += n
    if cur:
        parts.append(cur)
    return parts


def main():
    items = files()
    parts = split(items)
    DEST.mkdir(parents=True, exist_ok=True)
    for old in DEST.glob(f'{NAME}_Part*_of_*.zip'):
        old.unlink()
    manifest = {}
    for i, group in enumerate(parts, 1):
        path = DEST / f'{NAME}_Part{i}_of_{len(parts)}.zip'
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for rel in group:
                z.write(ROOT / rel, f'{NAME}/{rel}')
            if i == 1:
                lines = [f'{NAME} — {len(parts)} parts, {len(items)} files', '',
                         'Unzip every part into the same parent folder to restore the tree.', '']
                for j, g in enumerate(parts, 1):
                    lines.append(f'Part {j} ({len(g)} files):')
                    lines += [f'  {r}' for r in g]
                z.writestr(f'{NAME}/PACKAGE_PARTS.txt', '\n'.join(lines) + '\n')
        manifest[path.name] = {'files': len(group), 'uncompressed': sum(n for r, n in items if r in set(group)),
                               'zip_bytes': path.stat().st_size}
        print(f'{path.name}: {len(group)} files, {path.stat().st_size/1e6:.2f} MB zip')
    (DEST / f'{NAME}_PARTS.json').write_text(json.dumps(manifest, indent=2))
    print('parts:', len(parts), 'max zip MB:', round(max(v['zip_bytes'] for v in manifest.values()) / 1e6, 2))


def verify():
    expected = json.loads((ROOT / 'PACKAGE_SHA256.json').read_text())
    tmpbase=Path('/workspace/work/tmp_verify');tmpbase.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(tmpbase)) as td:
        for z in sorted(DEST.glob(f'{NAME}_Part*_of_*.zip')):
            with zipfile.ZipFile(z) as zf:
                zf.extractall(td)
        base = Path(td) / NAME
        bad, missing = [], []
        for rel, want in expected.items():
            p = base / rel
            if not p.exists():
                missing.append(rel); continue
            if hashlib.sha256(p.read_bytes()).hexdigest() != want:
                bad.append(rel)
        print('verified files:', len(expected), 'missing:', len(missing), 'mismatch:', len(bad))
        if missing[:5]:
            print('missing sample', missing[:5])
        if bad[:5]:
            print('bad sample', bad[:5])
        return not missing and not bad


if __name__ == '__main__':
    if '--verify' in argv:
        sys.exit(0 if verify() else 1)
    main()

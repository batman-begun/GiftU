#!/usr/bin/env python3
"""Create the owner's UAT ZIP without virtualenv, npm caches or workspace QA data."""
import hashlib
import subprocess
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
output = root / 'GiftU-GuBot-CP01-UAT.zip'
sources = []
for path in sorted(root.rglob('*')):
    relative = path.relative_to(root)
    if not path.is_file() or any(part in {'node_modules', '.venv', '__pycache__'} for part in relative.parts):
        continue
    if path == output or path.name in {'SHA256SUMS.txt', '.DS_Store', 'inline-preview.html'} or path.suffix == '.pyc':
        continue
    sources.append(path)
manifest = ''.join(hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + str(path.relative_to(root)) + '\n' for path in sources)
(root / 'SHA256SUMS.txt').write_text(manifest)
with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for path in sources + [root / 'SHA256SUMS.txt']:
        archive.write(path, 'GiftU-GuBot-CP01/' + str(path.relative_to(root)))
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=root, text=True).strip()
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    archive.writestr('GiftU-GuBot-CP01/CHECKPOINT.txt', f'Branch: {branch}\nCommit: {sha}\nBase: a9456a0f31916a1070dce15c3339db4a985b3a01\nScope: CP01 only, awaiting owner UAT. No production deployment.\n')
print(f'{output.name}: {output.stat().st_size:,} bytes; {len(sources) + 2} files')

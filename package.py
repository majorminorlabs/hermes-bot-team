"""Build a deterministic, history-free ZIP from explicitly listed source files."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import sys

root = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    sys.exit('Usage: python3 package.py ../hermes-bot-team.zip')
out = Path(sys.argv[1])
files = [line[2:] for line in (root / '.gitignore').read_text().splitlines()
         if line.startswith('!/')]
if len(set(files)) != 22 or len(files) != 22:
    sys.exit('Unexpected distribution manifest. Review .gitignore and package.py.')
sources = {}
for name in sorted(files):
    path = root / name
    if path.resolve() != path or root not in path.parents or not path.is_file():
        sys.exit('Invalid source: ' + name)
    data = path.read_bytes()
    data.decode('utf-8')
    sources[name] = data
with ZipFile(out, 'x') as archive:
    for name, data in sources.items():
        info = ZipInfo('hermes-bot-team/' + name)
        info.external_attr = 0o100644 << 16
        archive.writestr(info, data, compress_type=ZIP_DEFLATED)
print(hashlib.sha256(out.read_bytes()).hexdigest(), out.name, sep='  ')

"""Compare membership, byte size and SHA-256, including dotfiles."""
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[1]
records = json.loads((root/'MANIFEST.json').read_text())['files']
expected = {row['path']:row for row in records}
assert len(records) == len(expected)
actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
actual.remove('MANIFEST.json')
missing, extra = expected.keys()-actual, actual-expected.keys()
bad = []
for name in sorted(actual & expected.keys()):
    data = (root/name).read_bytes()
    row = expected[name]
    if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
        bad.append(name)
for label, names in [('missing', missing), ('extra', extra), ('mismatch', bad)]:
    print(label, len(names), *sorted(names))
raise SystemExit(int(bool(missing or extra or bad)))

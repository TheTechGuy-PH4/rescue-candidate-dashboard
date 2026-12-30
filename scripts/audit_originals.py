from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'docs/original-artifacts-manifest.json').read_text())
for f in manifest['files']:
 data=(root/f['preserved_path']).read_bytes()
 assert len(data)==f['bytes'] and hashlib.sha256(data).hexdigest()==f['sha256'],f['path']
actual={p.relative_to(root).as_posix() for p in (root/'archive/coursework').rglob('*') if p.is_file()}
assert actual=={f['preserved_path'] for f in manifest['files']}
print(f"Verified {len(actual)} byte-identical original coursework files.")

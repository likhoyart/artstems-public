"""Build the public Pages directory from the player and verified Google Drive packs."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parent
site = root / '_site'
site.mkdir(exist_ok=True)
for path in [root / 'index.html', root / 'THIRD-PARTY-NOTICES.txt', root / 'tutorial-030.mp4', root / 'tutorial-030.gif', root / 'tutorial-music-030.mp3', *root.glob('*.bin')]:
    shutil.copyfile(path, site / path.name)
model_name = 'speaker-case-9e229915bf.bin'
model = b''.join((root / (model_name + '.part' + str(i))).read_bytes() for i in range(2))
if hashlib.sha256(model).hexdigest() != '9e229915bf2d22f1c0258da3cff207ba3ad5e513cc48b98f2727c0c9e446c3ca':
    raise ValueError('Unexpected model content')
(site / model_name).write_bytes(model)
catalog = json.loads(re.search(r'<script type="application/json" id="recordings">(.*?)</script>', (site/'index.html').read_text(), re.S)[1])
sources = json.loads((root / 'library-source.json').read_text())
if {track['id'] for track in catalog} != set(sources):
    raise ValueError('Catalog and source manifest differ')
with tempfile.TemporaryDirectory() as work:
    for track in catalog:
        slug = track['id']
        source = sources[slug]
        url = 'https://drive.usercontent.google.com/download?export=download&confirm=t&id=' + source['fileId']
        pack = Path(work) / 'recording.zip'
        subprocess.run(['curl', '--fail', '--location', '--silent', '--show-error', '--retry', '3', '--max-time', '240', '--output', str(pack), url], check=True)
        with pack.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != source['sha256']:
                raise ValueError('Unexpected Google Drive content for ' + slug)
            dest = site / 'music' / slug
            dest.mkdir(parents=True, exist_ok=True)
            for i, entries in enumerate(track['blocks']):
                start = entries[0][0]
                end = sum(entries[-1])
                stream.seek(start)
                block = stream.read(end - start)
                if len(block) != end - start or any(block[offset-start:offset-start+4] != b'fLaC' for offset, size in entries):
                    raise ValueError(f'Invalid audio in {slug} segment {i}')
                (dest / f'{i}.bin').write_bytes(block)
        print(f"{track['title']}: verified and packaged {len(track['blocks'])} segments", flush=True)

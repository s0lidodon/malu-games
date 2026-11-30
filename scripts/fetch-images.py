"""Cache the exact storefront artwork referenced by the catalog snapshots."""
import concurrent.futures
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parents[1]
games=json.loads((ROOT/'dist/catalog.js').read_text(encoding='utf8').split('export const games = ',1)[1].rstrip(';\n'))
def download_once(game):
    target=ROOT/'dist'/game['image']['src']
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): return
    with urllib.request.urlopen(game['image']['source'],timeout=35) as response:
        data=response.read()
    if not data.startswith(b'\xff\xd8'): raise ValueError('Expected JPEG: '+game['id'])
    target.write_bytes(data)
def download(game):
    for attempt in range(3):
        try:
            download_once(game)
            return
        except Exception as error:
            if attempt==2:return game['id']+': '+str(error)

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        errors=[e for e in pool.map(download,games) if e]
    if errors: raise RuntimeError('\n'.join(errors))
    print(f'Cached {len(games)} storefront images.')

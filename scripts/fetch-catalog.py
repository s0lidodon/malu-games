"""Read public storefront metadata; keep source snapshots for reproducible builds."""
import concurrent.futures
import json
import pathlib
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)

def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'MaluGameCatalog/1.0'})
            with urllib.request.urlopen(req, timeout=25) as response:
                return json.load(response)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))

def steam(seed):
    app_id, title, profile = seed
    url = f'https://store.steampowered.com/api/appdetails?appids={app_id}&cc=cn&l=english'
    result = fetch(url).get(app_id, {})
    if not result.get('success'):
        return {'id': app_id, 'error': 'Store metadata unavailable', 'title': title}
    d = result['data']
    fields = ['name', 'type', 'steam_appid', 'is_free', 'platforms', 'price_overview',
              'genres', 'categories', 'release_date', 'supported_languages',
              'short_description', 'pc_requirements', 'mac_requirements', 'website',
              'developers', 'publishers', 'header_image', 'content_descriptors']
    return {'id': app_id, 'title': title, 'profile': profile, 'source': url,
            'checkedAt': '2026-11-30', 'store': {k: d.get(k) for k in fields}}

if __name__ == '__main__':
    seeds = {}
    for line in (DATA / 'pc-seeds.txt').read_text(encoding='utf-8-sig').splitlines():
        app_id, title, profile = line.split('|')
        seeds.setdefault(app_id, (app_id, title, profile))
    existing = json.loads((DATA / 'steam-snapshot.json').read_text(encoding='utf8')) if (DATA / 'steam-snapshot.json').exists() else []
    results = {x['id']: x for x in existing if 'store' in x}
    pending = [s for s in seeds.values() if s[0] not in results]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(steam, s): s for s in pending}
        for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
            seed = futures[future]
            try:
                result = future.result()
            except Exception as error:
                result = {'id': seed[0], 'error': str(error), 'title': seed[1]}
            results[seed[0]] = result
            (DATA / 'steam-snapshot.json').write_text(json.dumps(list(results.values()), ensure_ascii=False, indent=2), encoding='utf8')
            if i % 20 == 0 or i == len(pending):
                print(f'Steam metadata: {i}/{len(pending)}; successful: {sum("store" in r for r in results.values())}', flush=True)

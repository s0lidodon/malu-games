import concurrent.futures
import json
import pathlib
import re
import urllib.request
import importlib.util

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('fetch_catalog', ROOT / 'scripts/fetch-catalog.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
fetch = module.fetch

def mobile(line):
    app_id, title, profile, aliases, official = line.split('|')
    url = f'https://itunes.apple.com/lookup?id={app_id}&country=cn'
    response = fetch(url)
    if not response.get('results'):
        return {'id': app_id, 'title': title, 'error': 'No CN listing'}
    d = response['results'][0]
    fields = ['trackId', 'trackName', 'trackViewUrl', 'sellerName', 'bundleId', 'genres',
              'primaryGenreName', 'primaryGenreId', 'price', 'currency', 'description',
              'supportedDevices', 'minimumOsVersion', 'languageCodesISO2A', 'artworkUrl512',
              'currentVersionReleaseDate', 'version', 'contentAdvisoryRating']
    result = {'id': app_id, 'title': title, 'profile': profile, 'aliases': aliases.split(','),
              'official': official, 'source': url, 'checkedAt': '2026-11-30',
              'store': {k: d.get(k) for k in fields}}
    if official:
        try:
            req = urllib.request.Request(official, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15) as r:
                html = r.read().decode('utf8', errors='replace')
            evidence = re.search(r'.{0,100}(?:Android|android|安卓).{0,180}', html)
            result['androidEvidence'] = evidence.group(0) if evidence else None
        except Exception as e:
            result['officialError'] = str(e)
    return result

if __name__ == '__main__':
    seeds = (ROOT / 'data/mobile-seeds.txt').read_text(encoding='utf-8-sig').splitlines()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(mobile, seeds))
    (ROOT / 'data/mobile-snapshot.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')
    print(f'Mobile listings: {sum("store" in x for x in results)}/{len(seeds)}; official Android signals: {sum(bool(x.get("androidEvidence")) for x in results)}')

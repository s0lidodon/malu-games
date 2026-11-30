import concurrent.futures
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]

def fetch(line):
    game_id, package = line.split('|')
    url = 'https://sj.qq.com/appdetail/' + package
    result = {'id': game_id, 'package': package, 'source': url, 'checkedAt': '2026-11-30'}
    try:
        html = urllib.request.urlopen(url, timeout=20).read().decode('utf8', 'replace')
        match = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html)
        if not match:
            return {**result, 'error': 'No storefront data'}
        data = json.loads(match[1])
        def walk(x):
            if isinstance(x, dict):
                if x.get('pkg_name') == package and x.get('name') and x.get('download_url') and x.get('is_booking') != '1':
                    return x
                for value in x.values():
                    found = walk(value)
                    if found:
                        return found
            if isinstance(x, list):
                for value in x:
                    found = walk(value)
                    if found:
                        return found
        app = walk(data)
        if app:
            result['store'] = {k: app.get(k) for k in ['pkg_name', 'name', 'developer', 'description', 'tags', 'cate_name', 'version_name', 'update_time']}
        else:
            result['error'] = 'Matching released app not found'
    except Exception as e:
        result['error'] = str(e)
    return result

if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(fetch, (ROOT / 'data/android-seeds.txt').read_text(encoding='utf-8-sig').splitlines()))
    (ROOT / 'data/android-snapshot.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf8')
    for row in rows:
        print(row['id'], row.get('store', {}).get('name', row.get('error')), flush=True)

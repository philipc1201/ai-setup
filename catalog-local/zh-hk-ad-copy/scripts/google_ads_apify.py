"""Collect Hong Kong Google ads through an Apify actor (HTTP API, no SDK).

Usage:
  python -I -X utf8 google_ads_apify.py schema
  python -I -X utf8 google_ads_apify.py run <domains.json> <out_dir> [--limit N] [--per-domain N]

Needs the APIFY_TOKEN environment variable (never pass the token on the
command line). domains.json is a list of [industry, domain] pairs. Each domain
is one synchronous actor run; results go to <out_dir>/<domain>.json so a rerun
skips domains already done. The actor is silva95gustavo/google-ads-scraper;
check its input schema with `schema` before the first run, because
third-party actors change their fields. The actor's OCR reads English only,
so it stays off: Chinese text ads come back as archived images (imageUrl in
each variation) for a model to read; some carry text in headline/description.
"""
import json
import os
from concurrent.futures import ThreadPoolExecutor
import sys
from pathlib import Path

import requests

ACTOR = 'silva95gustavo~google-ads-scraper'
API = 'https://api.apify.com/v2'


def headers():
    token = os.environ.get('APIFY_TOKEN')
    if not token:
        sys.exit('APIFY_TOKEN is not set')
    return {'Authorization': f'Bearer {token}'}


def schema():
    h = headers()
    act = requests.get(f'{API}/acts/{ACTOR}', headers=h, timeout=30).json()['data']
    build_id = act['taggedBuilds']['latest']['buildId']
    build = requests.get(f'{API}/actor-builds/{build_id}', headers=h, timeout=30).json()['data']
    raw = build.get('inputSchema') or '{}'
    props = (json.loads(raw) if isinstance(raw, str) else raw).get('properties', {})
    for k, v in props.items():
        extra = v.get('enum') or v.get('default', v.get('prefill'))
        print(f"{k}: {v.get('type')} | {v.get('title', '')} | {str(extra)[:120]}")


def run(domains_file, out_dir, limit=0, per_domain=8, extra=None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    pairs = json.loads(Path(domains_file).read_text(encoding='utf-8'))
    if limit:
        pairs = pairs[:limit]
    h = headers()

    def one(pair):
        industry, domain = pair
        f = out / f'{domain}.json'
        if f.exists():
            return
        run_input = {'domains': [domain], 'region': 'HK', 'adFormat': 'TEXT', 'ocr': False,
                     'resultsLimit': per_domain, **(extra or {})}
        try:
            r = requests.post(f'{API}/acts/{ACTOR}/run-sync-get-dataset-items', headers=h,
                              json=run_input, params={'timeout': 280}, timeout=300)
            items = r.json() if r.status_code in (200, 201) else []
            status = r.status_code
        except requests.RequestException as e:
            items, status = [], type(e).__name__
        f.write_text(json.dumps({'industry': industry, 'domain': domain, 'status': status, 'items': items},
                                ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{domain}\t{status}\t{len(items) if isinstance(items, list) else "?"}', flush=True)

    with ThreadPoolExecutor(4) as ex:  # Apify free plan allows 5 concurrent runs
        list(ex.map(one, pairs))


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'schema':
        schema()
    elif len(sys.argv) >= 4 and sys.argv[1] == 'run':
        args = sys.argv[4:]
        lim = int(args[args.index('--limit') + 1]) if '--limit' in args else 0
        per = int(args[args.index('--per-domain') + 1]) if '--per-domain' in args else 8
        run(sys.argv[2], sys.argv[3], lim, per)
    else:
        sys.exit(__doc__)

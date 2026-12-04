"""Collect Hong Kong Meta ads through the Apify actor apify/facebook-ads-scraper.

Usage:
  python -I -X utf8 meta_ads_apify.py run <keywords.csv> <out_dir> [--skip N] [--per-keyword N]
  python -I -X utf8 meta_ads_apify.py prepare <raw_dir> <batches_dir> [--batch 40]

Needs the APIFY_TOKEN environment variable. `run` searches the Ad Library
(country HK, active ads, exact phrase) once per keyword and saves
<out_dir>/<industry>_<keyword>.json; a rerun skips keywords already done.
`--skip N` skips the first N keywords (for example ones collected earlier).
`prepare` flattens the raw output into batches for model classification: one
row per distinct ad with page name, page category, landing domain, CTA and
text. country=HK means shown in Hong Kong, not a Hong Kong advertiser, so the
classifier must check that.
"""
import json
import os
import re
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ACTOR = 'apify~facebook-ads-scraper'
API = 'https://api.apify.com/v2'
LIB = ('https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=HK'
       '&media_type=all&search_type=keyword_exact_phrase&q=')


def headers():
    token = os.environ.get('APIFY_TOKEN')
    if not token:
        sys.exit('APIFY_TOKEN is not set')
    return {'Authorization': f'Bearer {token}'}


def run(kw_file, out_dir, skip=0, per=3):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = [l.split(',', 1) for l in Path(kw_file).read_text(encoding='utf-8').splitlines()[1:] if ',' in l]
    rows = rows[skip:]
    h = headers()

    def one(row):
        industry, kw = row
        f = out / re.sub(r'[\\/:*?"<>| ]', '_', f'{industry}_{kw}.json')
        if f.exists():
            return
        try:
            r = requests.post(f'{API}/acts/{ACTOR}/run-sync-get-dataset-items', headers=h,
                              json={'startUrls': [{'url': LIB + urllib.parse.quote(kw)}], 'resultsLimit': per},
                              params={'timeout': 280}, timeout=300)
            items = r.json() if r.status_code in (200, 201) else []
            status = r.status_code
        except requests.RequestException as e:
            items, status = [], type(e).__name__
        f.write_text(json.dumps({'industry': industry, 'keyword': kw, 'status': status, 'items': items},
                                ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{kw}\t{status}\t{len(items) if isinstance(items, list) else "?"}', flush=True)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, rows))


def domain(url):
    host = urllib.parse.urlparse(url or '').netloc.lower()
    return host[4:] if host.startswith('www.') else host


def prepare(raw_dir, out_dir, size=40):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    for f in sorted(Path(raw_dir).glob('*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        for it in d.get('items') or []:
            if not isinstance(it, dict) or 'snapshot' not in it:
                continue
            s = it['snapshot'] or {}
            card = (s.get('cards') or [{}])[0]
            body = ((s.get('body') or {}).get('text') or card.get('body') or '').strip()
            if '{{' in body:
                body = card.get('body') or body
            key = (it.get('pageId'), body[:80])
            if not body or key in seen:
                continue
            seen.add(key)
            link = s.get('linkUrl') or card.get('linkUrl') or ''
            rows.append({
                'id': str(it.get('adArchiveID') or it.get('adArchiveId')),
                'keyword_industry': d['industry'], 'keyword': d['keyword'],
                'page': s.get('pageName') or it.get('pageName'),
                'page_category': s.get('pageCategories') or [],
                'page_url': s.get('pageProfileUri'),
                'byline': s.get('byline') or s.get('disclaimerLabel'),
                'domain': domain(link), 'cta': s.get('ctaText'),
                'format': s.get('displayFormat'), 'start': (it.get('startDateFormatted') or '')[:10],
                'title': s.get('title') or card.get('title'),
                'link_description': (s.get('linkDescription') or card.get('linkDescription') or '').strip(),
                'text': body[:1500],
            })
    for n in range(0, len(rows), size):
        (out / f'batch_{n // size:03d}.json').write_text(
            json.dumps(rows[n:n + size], ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(rows), 'ads,', (len(rows) + size - 1) // size, 'batches')


if __name__ == '__main__':
    a = sys.argv
    opt = lambda k, dflt: int(a[a.index(k) + 1]) if k in a else dflt
    if len(a) >= 4 and a[1] == 'run':
        run(a[2], a[3], opt('--skip', 0), opt('--per-keyword', 3))
    elif len(a) >= 4 and a[1] == 'prepare':
        prepare(a[2], a[3], opt('--batch', 40))
    else:
        sys.exit(__doc__)

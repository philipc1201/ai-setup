"""Prepare Apify Google ads output for model analysis.

Usage: python -I -X utf8 google_prepare.py <google_dir> <img_dir> <batches_dir> [--batch 25]

For each ad variation: if the actor returned Chinese text (headline/body), keep
the text; otherwise download the archived ad image (tpc.googlesyndication.com
only) to img_dir. Writes batch files listing, per ad, the industry, advertiser,
landing URL and either the text or the local image path.
"""
import json
import re
import sys
from pathlib import Path

import requests

CJK = re.compile('[一-鿿]')
ALLOWED = 'https://tpc.googlesyndication.com/archive/simgad/'


def main():
    src, img_dir, out_dir = (Path(p) for p in sys.argv[1:4])
    size = int(sys.argv[sys.argv.index('--batch') + 1]) if '--batch' in sys.argv else 25
    img_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    for f in sorted(src.glob('*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        for it in d.get('items') or []:
            for i, v in enumerate((it.get('variations') or [])[:1]):
                text = ' | '.join(x for x in (v.get('headline'), v.get('body') or v.get('description')) if x)
                key = (it.get('advertiserName'), text[:60] or v.get('imageUrl'))
                if key in seen:
                    continue
                seen.add(key)
                row = {'id': it.get('creativeId'), 'industry': d['industry'], 'domain': d['domain'], 'advertiser': it.get('advertiserName'),
                       'url': v.get('clickUrl'), 'days': it.get('numServedDays')}
                if CJK.search(text):
                    row['text'] = text[:500]
                elif (v.get('imageUrl') or '').startswith(ALLOWED):
                    p = img_dir / f"{it.get('creativeId')}_{i}.png"
                    if not p.exists():
                        try:
                            r = requests.get(v['imageUrl'], timeout=20)
                            if r.ok and r.headers.get('content-type', '').startswith('image/'):
                                p.write_bytes(r.content)
                        except requests.RequestException:
                            continue
                    if not p.exists():
                        continue
                    row['image'] = str(p.resolve())
                else:
                    continue
                rows.append(row)
    for n in range(0, len(rows), size):
        (out_dir / f'batch_{n // size:03d}.json').write_text(
            json.dumps(rows[n:n + size], ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(rows), 'ads,', sum('image' in r for r in rows), 'images,', (len(rows) + size - 1) // size, 'batches')


if __name__ == '__main__':
    main()

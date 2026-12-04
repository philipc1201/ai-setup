"""Merge per-ad analysis JSONL into one master table (CSV, opens in Excel).

Usage: python -I -X utf8 build_master.py <out.csv> <source>=<analysis_dir> [<source>=<analysis_dir> ...]

Example: build_master.py ads_master.csv meta=meta_analysis2 google=google_analysis2

One row per ad: source, id, brand, company, website, industry, category,
the page or advertiser name, keyword, quality and the main copy fields.
Older analysis without identity fields still gets a row, with brand taken
from the page or advertiser name and category left empty. Prints brand,
industry and category counts.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

COLS = ['source', 'id', 'brand', 'company', 'website', 'industry', 'category', 'page', 'keyword',
        'register', 'offer', 'trust', 'cta', 'headline_pattern', 'quality', 'strength', 'weakness']


def rows_from(source, d):
    for f in sorted(Path(d).glob('*.jsonl')):
        for line in f.read_text(encoding='utf-8').splitlines():
            if not line.strip().startswith('{'):
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            page = r.get('page') or r.get('advertiser') or ''
            out = {c: r.get(c, '') for c in COLS}
            out.update(source=source, page=page, brand=r.get('brand') or page,
                       website=r.get('website') or r.get('domain') or '')
            for c in ('offer', 'trust'):
                v = out[c]
                out[c] = ';'.join(v) if isinstance(v, list) else v
            yield out


def main():
    out, specs = sys.argv[1], sys.argv[2:]
    rows, seen = [], set()
    for s in specs:
        source, d = s.split('=', 1)
        for r in rows_from(source, d):
            key = (r['source'], r['id']) if r['id'] else (r['source'], r['page'], r['headline_pattern'])
            if key not in seen:
                seen.add(key)
                rows.append(r)
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'ads,', len({r['brand'] for r in rows}), 'brands')
    for c in ('source', 'industry', 'category'):
        print(c + ':', ', '.join(f'{k or "-"} {v}' for k, v in Counter(r[c] for r in rows).most_common()))


if __name__ == '__main__':
    main()

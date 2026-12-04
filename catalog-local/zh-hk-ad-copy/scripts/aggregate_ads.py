"""Aggregate per-ad analysis JSONL into per-industry statistics.

Usage: python -I -X utf8 aggregate_ads.py <analysis_dir> [<analysis_dir> ...] <out.md>

Each line follows scripts/ad_schema.md (social ads) or scripts/google_schema.md
(search ads, detected by desc_pattern). Writes counts for register, hook or
headline shape, offers, trust, CTAs and stock phrases, plus templates from the
best-rated ads.
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

NAMES = {'fnb': '餐飲', 'retail': '零售', 'health': '醫療', 'beauty': '美容健身', 'edu': '教育',
         'property': '地產家居', 'finance': '金融保險', 'pro': '專業服務', 'travel': '旅遊酒店',
         'ngo': '非牟利', 'tech': '科技電訊', 'logistics': '物流 B2B'}


def load(dirs):
    rows, seen = [], set()
    for f in [f for d in dirs for f in sorted(Path(d).glob('*.jsonl'))]:
        for line in f.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line.startswith('{'):
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            key = (r.get('page') or r.get('advertiser'), r.get('headline_pattern'), r.get('desc_pattern'))
            if key not in seen:
                seen.add(key)
                rows.append(r)
    return rows


def pct(c, n, k=8):
    return ', '.join(f'{x} {round(100 * v / n)}%' for x, v in c.most_common(k))


def multi(rows, field):
    c = Counter()
    for r in rows:
        v = r.get(field) or []
        for x in set(v if isinstance(v, list) else [v]):
            c[x] += 1
    return c


def structure(rows):
    c = Counter(' > '.join(r.get('structure', [])[:6]) for r in rows if r.get('structure'))
    return c


def block(title, rows):
    n = len(rows)
    google = any('desc_pattern' in r for r in rows)
    out = [f'## {title} (n={n})', '']
    singles = (('register', 'english_mix', 'headline_parts', 'keyword_first', 'price_in_text') if google
               else ('register', 'english_mix', 'length', 'hook', 'emoji', 'bullet_style'))
    for f in singles:
        out.append(f'- {f}: ' + pct(Counter(r.get(f) for r in rows), n))
    out.append('- offer: ' + pct(multi(rows, 'offer'), n, 10))
    out.append('- trust: ' + pct(multi(rows, 'trust'), n, 10))
    if not google:
        out.append('- terms: ' + pct(Counter(bool(r.get('terms')) for r in rows), n))
    out.append('- CTA: ' + pct(Counter(r.get('cta') for r in rows if r.get('cta')), n, 15))
    out.append('- phrases: ' + pct(multi(rows, 'phrases'), n, 20))
    if not google:
        out.append('- structures: ' + pct(structure(rows), n, 5))
    q = [r['quality'] for r in rows if isinstance(r.get('quality'), (int, float))]
    if q:
        out.append(f'- quality mean {statistics.mean(q):.1f}')
    best = sorted(rows, key=lambda r: -(r.get('quality') or 0))[:12]
    out.append('- top headline templates:')
    for r in best:
        if google:
            out.append(f"  - q{r.get('quality')} {r.get('headline_pattern', '')} / {r.get('desc_pattern', '')} | {r.get('strength', '')}")
        else:
            out.append(f"  - q{r.get('quality')} [{r.get('hook')}] {r.get('headline_pattern', '')} | {r.get('strength', '')}")
    weak = Counter(r.get('weakness') for r in rows if r.get('weakness'))
    out.append('- weaknesses: ' + ' ; '.join(w for w, _ in weak.most_common(12)))
    return '\n'.join(out)


def main():
    rows = load(sys.argv[1:-1])
    by = defaultdict(list)
    for r in rows:
        by[r.get('industry')].append(r)
    parts = [f'# Aggregate of {len(rows)} ads', '', block('全部', rows)]
    for k in sorted(by, key=lambda k: -len(by[k])):
        parts += ['', block(f'{NAMES.get(k, k)} {k}', by[k])]
    Path(sys.argv[-1]).write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print(len(rows), 'ads aggregated')


if __name__ == '__main__':
    main()

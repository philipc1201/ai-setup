"""Aggregate per-site analysis JSONL into per-industry statistics.

Usage: python -I -X utf8 aggregate.py <analysis_dir> <out.md>

Reads every *.jsonl in analysis_dir (one object per site, see the analysis
schema) and writes counts, typical home-page section order, nav labels, CTAs,
trust devices and the templates from the best-rated sites.
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

NAMES = {'fnb': '餐飲', 'retail': '零售', 'health': '醫療', 'beauty': '美容健身', 'edu': '教育',
         'property': '地產家居', 'finance': '金融保險', 'pro': '專業服務', 'travel': '旅遊酒店',
         'ngo': '非牟利', 'tech': '科技電訊', 'logistics': '物流 B2B'}


def load(d):
    rows = []
    for f in sorted(Path(d).glob('*.jsonl')):
        for line in f.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if line.startswith('{'):
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    seen, out = set(), []
    for r in rows:
        if r.get('domain') not in seen:
            seen.add(r.get('domain'))
            out.append(r)
    return out


def pct(c, n, k=8):
    return ', '.join(f'{x} {round(100 * v / n)}%' for x, v in c.most_common(k))


def section_order(rows):
    pos, cnt = defaultdict(list), Counter()
    for r in rows:
        secs = [s for s in r.get('home_sections', []) if s != 'other']
        for i, s in enumerate(dict.fromkeys(secs)):
            pos[s].append(i / max(len(secs) - 1, 1))
            cnt[s] += 1
    n = len(rows)
    common = [s for s, v in cnt.items() if v / n >= 0.2]
    common.sort(key=lambda s: statistics.median(pos[s]))
    return ' → '.join(f'{s} ({round(100 * cnt[s] / n)}%)' for s in common)


def block(title, rows):
    n = len(rows)
    lines = [f'## {title} (n={n})', '']
    lines.append('- register: ' + pct(Counter(r.get('register') for r in rows), n))
    lines.append('- english_mix: ' + pct(Counter(r.get('english_mix') for r in rows), n))
    lines.append('- home order: ' + section_order(rows))
    lines.append('- nav labels: ' + pct(Counter(x for r in rows for x in set(r.get('nav', []))), n, 15))
    lines.append('- page types: ' + pct(Counter(x for r in rows for x in set(r.get('page_types', []))), n, 12))
    lines.append('- CTAs: ' + pct(Counter(x for r in rows for x in set(r.get('cta_labels', []))), n, 15))
    lines.append('- trust: ' + pct(Counter(x for r in rows for x in set(r.get('trust_devices', []))), n, 10))
    lines.append('- phrases: ' + pct(Counter(x for r in rows for x in set(r.get('recurring_phrases', []))), n, 15))
    q = [r.get('copy_quality') for r in rows if isinstance(r.get('copy_quality'), (int, float))]
    if q:
        lines.append(f'- quality mean {statistics.mean(q):.1f}')
    best = sorted((r for r in rows if not r.get('thin')), key=lambda r: -(r.get('copy_quality') or 0))[:8]
    lines.append('- templates from top-rated sites:')
    for r in best:
        pats = [r.get('hero', {}).get('pattern', '')] + r.get('headline_patterns', [])
        lines.append(f"  - q{r.get('copy_quality')}: " + ' ; '.join(p for p in pats if p))
    lines.append('- common weaknesses: ' + ' ; '.join(r['weaknesses'] for r in rows if r.get('weaknesses'))[:800])
    return '\n'.join(lines)


def main():
    rows = load(sys.argv[1])
    by = defaultdict(list)
    for r in rows:
        by[r.get('industry')].append(r)
    parts = [f'# Aggregate of {len(rows)} sites', '', block('全部', rows)]
    for k in sorted(by, key=lambda k: -len(by[k])):
        parts += ['', block(f'{NAMES.get(k, k)} {k}', by[k])]
    Path(sys.argv[2]).write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print(len(rows), 'sites aggregated')


if __name__ == '__main__':
    main()

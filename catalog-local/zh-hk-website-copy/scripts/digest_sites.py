"""Turn crawled site JSON into compact text digests, grouped into batches.

Usage: python -I -X utf8 digest_sites.py <raw_dir> <out_dir> [--batch 15]

Only sites with status ok are included. Each batch file holds the digests of
up to --batch sites, ready for a model to classify against the analysis schema.
"""
import argparse
import json
from pathlib import Path


def cut(s, n):
    s = s or ''
    return s if len(s) <= n else s[:n] + '…'


def digest(r):
    pages = r['pages']
    home = pages['home']
    lines = [f"### {r['domain']} ({r['industry']})", f"url: {r.get('final_url', '')}"]
    lines.append(f"title: {cut(home['title'], 100)}")
    if home['meta_description'] or home['og_description']:
        lines.append(f"meta: {cut(home['meta_description'] or home['og_description'], 160)}")
    nav = []
    for n in home.get('nav', []):
        nav.append(n['label'] + (f" [{' / '.join(n['children'][:8])}]" if n['children'] else ''))
    lines.append('nav: ' + ' | '.join(nav)[:600])
    lines.append('home sections (tag: heading | text | CTAs):')
    for b in home['outline'][:30]:
        cta = f" | CTA: {', '.join(b['ctas'][:4])}" if b['ctas'] else ''
        lines.append(f"- {b['tag']}: {cut(b['heading'], 60)} | {cut(b['text'], 140)}{cta}")
    if len(home['outline']) < 4:
        lines.append(f"home text: {cut(home['text'], 900)}")
    for kind in ('about', 'service', 'pricing', 'contact', 'faq'):
        p = pages.get(kind)
        if not p:
            continue
        heads = [cut(b['heading'], 40) for b in p['outline'] if b['heading']][:12]
        lines.append(f"{kind} page ({cut(p['title'], 60)}): headings: {' / '.join(heads)}")
        first = next((b['text'] for b in p['outline'] if b['text']), '') or p['text']
        lines.append(f"  first text: {cut(first, 300)}")
    if home.get('footer_links'):
        lines.append('footer: ' + ' | '.join(home['footer_links'][:25]))
    sm = r.get('sitemap')
    if sm and not sm.get('is_index'):
        lines.append(f"sitemap: {sm['urls']} urls, top: " + ', '.join(f'{k}({v})' for k, v in sm['top_segments'][:10]))
    lines.append(f"forms on home: {home['forms']}")
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw')
    ap.add_argument('out')
    ap.add_argument('--batch', type=int, default=15)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    recs = []
    for f in sorted(Path(a.raw).glob('*.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        if r.get('status') == 'ok':
            recs.append(r)
    recs.sort(key=lambda r: (r['industry'], r['domain']))
    for i in range(0, len(recs), a.batch):
        chunk = recs[i:i + a.batch]
        (out / f'batch_{i // a.batch:03d}.md').write_text('\n\n'.join(digest(r) for r in chunk), encoding='utf-8')
    print(f'{len(recs)} sites -> {(len(recs) + a.batch - 1) // a.batch} batches')


if __name__ == '__main__':
    main()

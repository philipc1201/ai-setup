"""Crawl Hong Kong websites for copy and structure analysis.

Usage: python -I crawl_sites.py <seeds.csv> <out_dir> [--limit N] [--workers N]

seeds.csv has columns industry,domain. For each site it fetches the home page,
switches to the Traditional Chinese version when one is linked, then fetches up
to five key pages (about, services, pricing, contact, FAQ ...). It respects
robots.txt and writes one JSON file per site to out_dir. Raw text stays outside
the repository; only distilled patterns go into the skill.
"""
import argparse
import concurrent.futures as cf
import csv
import json
import re
import sys
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0 Safari/537.36 hk-copy-study')
TIMEOUT = 20
PAGE_DELAY = 1.0
TRAD = set('這們為個會來與說時業務國學開關發實體對過還應點從問麼經樣讓們專門頁員費價')
SIMP = set('这们为个会来与说时业务国学开关发实体对过还应点从问么经样让们专门页员费价')
ZH_HINTS = re.compile(r'(/|=|\b)(zh[-_]?hk|zh[-_]?tw|zh[-_]?hant|tc|chi|cht|hk[-_]?zh|zh)(/|$|&|\b)', re.I)
KEY_PAGES = [
    ('about', r'about|關於|簡介|我們|story|故事|公司'),
    ('service', r'service|服務|product|產品|solution|方案|treatment|療程|course|課程|menu|菜單|programme|program'),
    ('pricing', r'pric|價|收費|費用|plan|套餐|fee|offer|優惠|promotion'),
    ('contact', r'contact|聯絡|聯繫|查詢|enquir|branch|分店|location|地址|預約|booking|book'),
    ('faq', r'faq|常見問題|問與答|q&a'),
]
NOISE = re.compile(r'cookie|consent|gdpr|onetrust', re.I)
CTA_CLASS = re.compile(r'btn|button|cta', re.I)


def cjk_profile(text):
    cjk = sum(1 for c in text if '一' <= c <= '鿿')
    trad = sum(1 for c in text if c in TRAD)
    simp = sum(1 for c in text if c in SIMP)
    return cjk, trad, simp


def is_trad(text):
    cjk, trad, simp = cjk_profile(text)
    kana = sum(1 for c in text if '぀' <= c <= 'ヿ')
    return cjk >= 80 and trad > simp * 2 and kana < cjk * 0.05


class Fetcher:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({'User-Agent': UA, 'Accept-Language': 'zh-HK,zh-Hant;q=0.9,en;q=0.5'})
        self.robots = {}

    def allowed(self, url):
        p = urlparse(url)
        base = f'{p.scheme}://{p.netloc}'
        if base not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = self.s.get(base + '/robots.txt', timeout=10)
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except requests.RequestException:
                rp.parse([])
            self.robots[base] = rp
        return self.robots[base].can_fetch('*', url)

    def get(self, url):
        if not self.allowed(url):
            return None, 'robots'
        try:
            r = self.s.get(url, timeout=TIMEOUT, allow_redirects=True)
        except requests.RequestException as e:
            return None, type(e).__name__
        if r.status_code != 200 or 'html' not in r.headers.get('content-type', ''):
            return None, f'http {r.status_code}'
        r.encoding = r.apparent_encoding if not r.encoding or r.encoding.lower() == 'iso-8859-1' else r.encoding
        return r, None


def clean(t):
    return re.sub(r'\s+', ' ', t or '').strip()


def link_items(container, base):
    out = []
    for a in container.find_all('a', href=True):
        t = clean(a.get_text(' '))
        if t and len(t) <= 40:
            out.append({'text': t, 'href': urljoin(base, a['href'])})
    return out


def nav_tree(soup, base):
    navs = soup.find_all('nav') + soup.select('header') + soup.select('[class*=menu], [class*=nav]')[:10]
    best = []
    for n in navs:
        items = []
        for li in n.find_all('li', recursive=True):
            if li.find_parent('li'):
                continue
            a = li.find('a')
            label = clean(a.get_text(' ')) if a else clean(li.get_text(' '))[:40]
            if not label:
                continue
            subs = [clean(x.get_text(' ')) for x in li.select('li a')]
            items.append({'label': label[:40], 'href': urljoin(base, a['href']) if a and a.get('href') else '',
                          'children': [s for s in subs if s][:15]})
        if len(items) > len(best):
            best = items
    if not best and navs:
        best = [{'label': i['text'], 'href': i['href'], 'children': []} for i in link_items(navs[0], base)]
    return best[:20]


def outline(body):
    """Sequence of headings with the text that follows them, plus CTAs per block."""
    blocks, cur = [], None
    for el in body.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'a', 'button']):
        if el.find_parent(['nav', 'footer', 'script', 'style', 'noscript']):
            continue
        if el.name in ('h1', 'h2', 'h3', 'h4'):
            t = clean(el.get_text(' '))
            if t:
                cur = {'tag': el.name, 'heading': t[:120], 'text': '', 'ctas': []}
                blocks.append(cur)
            continue
        if cur is None:
            cur = {'tag': 'pre', 'heading': '', 'text': '', 'ctas': []}
            blocks.append(cur)
        if el.name in ('a', 'button'):
            cls = ' '.join(el.get('class', []))
            t = clean(el.get_text(' '))
            if t and len(t) <= 20 and (el.name == 'button' or CTA_CLASS.search(cls)):
                if t not in cur['ctas']:
                    cur['ctas'].append(t)
        elif el.name in ('p', 'li') and not el.find_parent(['p', 'li']) and len(cur['text']) < 600:
            t = clean(el.get_text(' '))
            if t:
                cur['text'] += t + ' '
    for b in blocks:
        b['text'] = b['text'].strip()[:600]
    return [b for b in blocks if b['heading'] or b['text']][:60]


def parse_page(html, url):
    soup = BeautifulSoup(html, 'lxml')
    for t in soup(['script', 'style', 'noscript', 'svg', 'iframe']):
        t.decompose()
    for t in soup.find_all(attrs={'id': NOISE}) + soup.find_all(class_=NOISE):
        if t.name not in ('html', 'body'):
            t.decompose()
    title = clean(soup.title.get_text()) if soup.title else ''
    md = soup.find('meta', attrs={'name': re.compile('^description$', re.I)})
    og = soup.find('meta', attrs={'property': 'og:description'})
    body = soup.body or soup
    footer = soup.find('footer')
    text = clean(body.get_text(' '))
    return soup, {
        'url': url,
        'lang': (soup.html.get('lang') if soup.html else '') or '',
        'title': title[:200],
        'meta_description': clean(md.get('content'))[:300] if md else '',
        'og_description': clean(og.get('content'))[:300] if og else '',
        'nav': nav_tree(soup, url),
        'outline': outline(body),
        'footer_links': [i['text'] for i in link_items(footer, url)][:40] if footer else [],
        'forms': len(soup.find_all('form')),
        'text_len': len(text),
        'text': text[:8000],
    }


def zh_urls(soup, url):
    """Candidate URLs for the Traditional Chinese version, best first."""
    out = []
    for l in soup.find_all('link', rel='alternate', hreflang=True):
        h = l['hreflang'].lower()
        if h in ('zh-hk', 'zh-hant', 'zh-hant-hk', 'zh-tw', 'zh') and l.get('href'):
            out.append(urljoin(url, l['href']))
    for a in soup.find_all('a', href=True):
        t = clean(a.get_text())
        if t in ('繁', '繁體', '繁體中文', '中文', '繁中', '中', 'TC', '繁體版') or (ZH_HINTS.search(a['href']) and t in ('', '中文', '繁', '繁體')):
            out.append(urljoin(url, a['href']))
    p = urlparse(url)
    m = re.search(r'/(en|en-hk|en-us|en_us|eng)(?=/|$)', p.path, re.I)
    for code in ('zh-hk', 'tc', 'zh-hant', 'zh', 'chi', 'zh_hk'):
        if m:
            out.append(p._replace(path=p.path[:m.start()] + '/' + code + p.path[m.end():]).geturl())
        else:
            out.append(f'{p.scheme}://{p.netloc}/{code}/')
    seen, res = set(), []
    for u in out:
        if u != url and u not in seen:
            seen.add(u)
            res.append(u)
    return res[:6]


def pick_key_pages(soup, home, nav):
    host = urlparse(home).netloc
    cands = [(n['label'], n['href']) for n in nav if n.get('href')]
    cands += [(clean(a.get_text(' ')), urljoin(home, a['href'])) for a in soup.find_all('a', href=True)]
    chosen, seen = {}, {home.rstrip('/')}
    for kind, pat in KEY_PAGES:
        rx = re.compile(pat, re.I)
        for label, href in cands:
            p = urlparse(href)
            if p.netloc != host or p.scheme not in ('http', 'https'):
                continue
            key = href.split('#')[0].rstrip('/')
            if key in seen:
                continue
            if rx.search(label) or rx.search(p.path):
                chosen[kind] = key
                seen.add(key)
                break
    return chosen


def sitemap_summary(f, home):
    p = urlparse(home)
    url = f'{p.scheme}://{p.netloc}/sitemap.xml'
    try:
        r = f.s.get(url, timeout=10)
    except requests.RequestException:
        return None
    if r.status_code != 200 or '<' not in r.text[:200]:
        return None
    locs = re.findall(r'<loc>\s*([^<]+)\s*</loc>', r.text)[:5000]
    sections = {}
    for loc in locs:
        seg = [s for s in urlparse(loc).path.split('/') if s]
        k = seg[0] if seg else '/'
        sections[k] = sections.get(k, 0) + 1
    top = sorted(sections.items(), key=lambda x: -x[1])[:25]
    return {'urls': len(locs), 'is_index': '<sitemapindex' in r.text[:500], 'top_segments': top}


def crawl(industry, domain, f=None):
    f = f or Fetcher()
    rec = {'industry': industry, 'domain': domain, 'status': 'ok', 'pages': {}}
    r, err = None, None
    for u in (f'https://{domain}/', f'https://www.{domain}/', f'http://{domain}/'):
        if domain.startswith('www.') and 'www.www' in u:
            continue
        r, err = f.get(u)
        if r:
            break
    if not r:
        rec['status'] = f'fail: {err}'
        return rec
    home = r.url
    soup, page = parse_page(r.text, home)
    if not is_trad(page['text']):
        for zh in zh_urls(soup, home):
            time.sleep(PAGE_DELAY)
            r2, _ = f.get(zh)
            if r2:
                soup2, page2 = parse_page(r2.text, r2.url)
                if is_trad(page2['text']):
                    home, soup, page = r2.url, soup2, page2
                    break
    rec['final_url'] = home
    rec['pages']['home'] = page
    cjk, trad, simp = cjk_profile(page['text'])
    rec['cjk'] = {'cjk': cjk, 'trad': trad, 'simp': simp}
    rec['is_trad'] = is_trad(page['text'])
    rec['needs_js'] = page['text_len'] < 400
    if not rec['is_trad']:
        rec['status'] = 'not-trad' if not rec['needs_js'] else 'needs-js'
        return rec
    for kind, url in pick_key_pages(soup, home, page['nav']).items():
        time.sleep(PAGE_DELAY)
        rr, _ = f.get(url)
        if rr:
            _, p = parse_page(rr.text, rr.url)
            p.pop('nav', None)
            rec['pages'][kind] = p
    rec['sitemap'] = sitemap_summary(f, home)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seeds')
    ap.add_argument('out')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--workers', type=int, default=6)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(a.seeds, encoding='utf-8')))
    if a.limit:
        rows = rows[:a.limit]
    todo = [r for r in rows if not (out / f"{r['domain']}.json").exists()]

    def job(row):
        try:
            rec = crawl(row['industry'], row['domain'])
        except Exception as e:  # keep going on odd pages
            rec = {'industry': row['industry'], 'domain': row['domain'], 'status': f'error: {e!r}'[:200]}
        (out / f"{row['domain']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
        return row['domain'], rec['status'], len(rec.get('pages', {}))

    with cf.ThreadPoolExecutor(a.workers) as ex:
        for dom, st, n in ex.map(job, todo):
            print(f'{dom}\t{st}\t{n}', flush=True)


if __name__ == '__main__':
    sys.exit(main())

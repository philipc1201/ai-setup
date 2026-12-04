(() => {
  const t = document.body.innerText;
  const total = (t.match(/~?([\d,]+) results?/) || [])[1] || '0';
  const chunks = t.split(/Library ID: /).slice(1);
  const seen = new Set(), perPage = {}, ads = [];
  for (const c of chunks) {
    const id = c.split('\n')[0].trim();
    const started = ((c.match(/Started running on ([^\n·]+)/) || [])[1] || '').trim();
    const i = c.indexOf('\nSponsored\n');
    if (i < 0) continue;
    const before = c.slice(0, i).split('\n').map(s => s.trim()).filter(Boolean);
    const page = before[before.length - 1] || '';
    let body = c.slice(i + 11).split(/\n(?:Active|Inactive)\n/)[0];
    body = body.replace(/\u200b/g, '').replace(/\n{2,}/g, '\n').replace(/\d+:\d+ \/ \d+:\d+/g, '').trim();
    const key = body.slice(0, 120);
    if (seen.has(key) || (perPage[page] || 0) >= 2) continue;
    seen.add(key); perPage[page] = (perPage[page] || 0) + 1;
    ads.push({ id, started, page, body: body.slice(0, 600) });
    if (ads.length >= 20) break;
  }
  return JSON.stringify({ total, ads });
})()

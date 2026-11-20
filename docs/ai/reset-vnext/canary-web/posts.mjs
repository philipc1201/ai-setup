export function createPost(input, id) {
  const title = String(input.title ?? '').trim();
  if (!title || Array.from(title).length > 120) throw new RangeError('請輸入 1 至 120 字的內容標題。');
  if (!['Instagram', 'Threads', 'YouTube'].includes(input.platform)) throw new RangeError('請選擇發佈平台。');
  if (!['draft', 'ready', 'published'].includes(input.status)) throw new RangeError('請選擇內容狀態。');
  const date = String(input.date ?? '');
  const parsed = new Date(`${date}T00:00:00Z`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || Number.isNaN(parsed.valueOf()) || parsed.toISOString().slice(0, 10) !== date) {
    throw new RangeError('請輸入有效的預定日期。');
  }
  return { id, title, platform: input.platform, date, status: input.status };
}

export function selectPosts(posts, { platform = 'all', status = 'all' } = {}) {
  return posts.filter(post => (platform === 'all' || post.platform === platform) && (status === 'all' || post.status === status))
    .sort((a, b) => a.date.localeCompare(b.date));
}

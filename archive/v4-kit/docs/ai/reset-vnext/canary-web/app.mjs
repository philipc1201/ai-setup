import { createPost, selectPosts } from './posts.mjs';

const posts = [
  { id: 'seed-1', title: '香港小店的一天：由第一杯手沖咖啡，到打烊前最後一個笑容', platform: 'Instagram', date: '2026-09-21', status: 'ready' },
  { id: 'seed-2', title: '「好內容」一定要每日出？聊聊創作節奏、留白與持續進步。', platform: 'Threads', date: '2026-09-22', status: 'draft' },
  { id: 'seed-3', title: '幕後製作／Behind the scenes：30 秒短片的三個小細節', platform: 'YouTube', date: '2026-09-23', status: 'published' }
];
const statusNames = { draft: '構思中', ready: '準備發佈', published: '已發佈' };
const list = document.querySelector('#post-list');
const platformFilter = document.querySelector('#platform-filter');
const statusFilter = document.querySelector('#status-filter');
const dateFormatter = new Intl.DateTimeFormat('zh-HK', { month: 'short', day: 'numeric', weekday: 'short', timeZone: 'UTC' });

function render() {
  const visible = selectPosts(posts, { platform: platformFilter.value, status: statusFilter.value });
  list.replaceChildren();
  for (const post of visible) {
    const item = document.querySelector('#post-template').content.cloneNode(true);
    item.querySelector('h3').textContent = post.title;
    item.querySelector('.platform-label').textContent = post.platform;
    const status = item.querySelector('.status-label');
    status.textContent = statusNames[post.status];
    status.dataset.status = post.status;
    item.querySelector('.post-date').textContent = dateFormatter.format(new Date(`${post.date}T00:00:00Z`));
    list.append(item);
  }
  document.querySelector('#empty-state').hidden = visible.length !== 0;
  document.querySelector('#result-count').textContent = `顯示 ${visible.length} 篇`;
  document.querySelector('#total-count').textContent = posts.length;
  document.querySelector('#ready-count').textContent = posts.filter(post => post.status === 'ready').length;
  document.querySelector('#published-count').textContent = posts.filter(post => post.status === 'published').length;
}
platformFilter.addEventListener('change', render);
statusFilter.addEventListener('change', render);
document.querySelector('#reset-filters').addEventListener('click', () => {
  platformFilter.value = 'all'; statusFilter.value = 'all'; render();
});
document.querySelector('#post-form').addEventListener('submit', event => {
  event.preventDefault();
  const error = document.querySelector('#form-error');
  const success = document.querySelector('#form-success');
  error.hidden = true; success.textContent = '';
  try {
    const post = createPost(Object.fromEntries(new FormData(event.currentTarget)), crypto.randomUUID());
    posts.push(post);
    platformFilter.value = 'all'; statusFilter.value = 'all';
    render(); event.currentTarget.reset();
    success.textContent = `已加入「${post.title}」。`;
  } catch (problem) {
    error.textContent = problem.message; error.hidden = false; error.focus();
  }
});
render();

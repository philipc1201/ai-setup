import test from 'node:test';
import assert from 'node:assert/strict';
import { createPost, selectPosts } from './posts.mjs';

test('adding a Chinese title preserves text and normalizes outer whitespace', () => {
  assert.deepEqual(createPost({ title: '  香港小店：星期五開箱／Behind the scenes 01  ', platform: 'Instagram', date: '2026-09-21', status: 'ready' }, 'new-1'), {
    id: 'new-1', title: '香港小店：星期五開箱／Behind the scenes 01', platform: 'Instagram', date: '2026-09-21', status: 'ready'
  });
});

test('invalid or empty input cannot silently become a scheduled post', () => {
  const input = { title: '新帖文', platform: 'Threads', date: '2026-09-21', status: 'draft' };
  for (const [field, value] of [['title', '  '], ['date', '2026-02-31'], ['date', ''], ['platform', 'Unknown'], ['status', 'unknown']]) {
    assert.throws(() => createPost({ ...input, [field]: value }, 'invalid'), { name: 'RangeError' });
  }
});

const posts = [
  { id: 'a', title: '甲', platform: 'Instagram', status: 'draft', date: '2026-09-23' },
  { id: 'b', title: '乙', platform: 'Instagram', status: 'ready', date: '2026-09-21' },
  { id: 'c', title: '丙', platform: 'Threads', status: 'ready', date: '2026-09-22' }
];

test('platform and status filters combine rather than showing either condition', () => {
  assert.deepEqual(selectPosts(posts, { platform: 'Instagram', status: 'ready' }).map(p => p.id), ['b']);
  assert.deepEqual(selectPosts(posts, { platform: 'YouTube', status: 'ready' }), []);
});

test('all posts are ordered by planned date without mutating the source list', () => {
  assert.deepEqual(selectPosts(posts, { platform: 'all', status: 'all' }).map(p => p.id), ['b', 'c', 'a']);
  assert.deepEqual(posts.map(p => p.id), ['a', 'b', 'c']);
});

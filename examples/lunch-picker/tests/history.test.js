import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadRecent, saveMeal } from '../src/store/history.js';

function fakeStorage() {
  const box = {};
  return { getItem: (k) => box[k] ?? null, setItem: (k, v) => { box[k] = v; } };
}

test('먹은 메뉴가 맨 앞에 쌓인다', () => {
  const s = fakeStorage();
  saveMeal('냉면', s);
  saveMeal('국밥', s);
  assert.deepEqual(loadRecent(s), ['국밥', '냉면']);
});

test('기록은 10개까지만 남긴다', () => {
  const s = fakeStorage();
  for (let i = 0; i < 12; i++) saveMeal(`메뉴${i}`, s);
  assert.equal(loadRecent(s).length, 10);
});

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { explain } from '../src/rules/reasons.js';

test('날씨·기분이 맞으면 둘 다 이유에 들어간다', () => {
  const choice = { name: '국밥', tags: ['cold', 'tired'] };
  assert.equal(explain(choice, { weather: 'cold', mood: 'tired' }), '추운 날이고 피곤한 날에 잘 어울려요.');
});

test('아무것도 안 맞으면 무난한 메뉴라고 말한다', () => {
  const choice = { name: '김밥', tags: [] };
  assert.equal(explain(choice, { weather: 'hot', mood: 'happy' }), '예산 안에서 가장 무난한 메뉴예요.');
});

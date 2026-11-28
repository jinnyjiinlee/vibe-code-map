import { test } from 'node:test';
import assert from 'node:assert/strict';
import { pickMenu } from '../src/rules/pick.js';

test('비 오는 날엔 국물 메뉴가 뽑힌다', () => {
  const choice = pickMenu({ weather: 'rainy', mood: 'tired', budget: 10000 });
  assert.equal(choice.name, '김치찌개');
});

test('최근 3번 안에 먹은 메뉴는 다시 안 고른다', () => {
  const choice = pickMenu({ weather: 'rainy', mood: 'tired', budget: 10000 }, ['김치찌개']);
  assert.notEqual(choice.name, '김치찌개');
});

test('예산 안에 맞는 메뉴가 없으면 null', () => {
  assert.equal(pickMenu({ weather: 'sunny', mood: 'happy', budget: 3000 }), null);
});

test('점수가 같으면 더 싼 메뉴', () => {
  const menus = [
    { name: 'A', price: 9000, tags: ['sunny'] },
    { name: 'B', price: 7000, tags: ['sunny'] },
  ];
  assert.equal(pickMenu({ weather: 'sunny', mood: 'normal', budget: 0 }, [], menus).name, 'B');
});

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { scoreMenu } from '../src/rules/score.js';

const soup = { name: '국밥', price: 9000, tags: ['cold', 'tired'] };

test('날씨와 기분이 다 맞으면 3점', () => {
  assert.equal(scoreMenu(soup, { weather: 'cold', mood: 'tired', budget: 10000 }), 3);
});

test('날씨만 맞으면 2점', () => {
  assert.equal(scoreMenu(soup, { weather: 'cold', mood: 'happy', budget: 10000 }), 2);
});

test('예산을 넘으면 탈락(-1)', () => {
  assert.equal(scoreMenu(soup, { weather: 'cold', mood: 'tired', budget: 8000 }), -1);
});

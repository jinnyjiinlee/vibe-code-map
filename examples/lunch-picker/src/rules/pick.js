// 메뉴 전부에 점수를 매겨 가장 높은 것 하나를 고른다.
// 최근 3번 안에 먹은 메뉴는 빼서 같은 걸 연달아 먹지 않게 한다.
import { MENUS } from './menus.js';
import { scoreMenu } from './score.js';

export const SKIP_RECENT = 3;

export function pickMenu(answer, recent = [], menus = MENUS) {
  const skip = recent.slice(0, SKIP_RECENT);
  const ranked = menus
    .filter((menu) => !skip.includes(menu.name))
    .map((menu) => ({ ...menu, score: scoreMenu(menu, answer) }))
    .filter((menu) => menu.score >= 0)
    .sort((a, b) => b.score - a.score || a.price - b.price);
  return ranked[0] || null;
}

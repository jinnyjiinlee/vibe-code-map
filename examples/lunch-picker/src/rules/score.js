// 메뉴 하나에 점수를 매기는 규칙.
// 날씨가 맞으면 +2, 기분이 맞으면 +1, 예산을 넘으면 탈락(-1).
export const WEATHER_POINT = 2;
export const MOOD_POINT = 1;

export function scoreMenu(menu, answer) {
  if (answer.budget && menu.price > answer.budget) return -1;
  let score = 0;
  if (menu.tags.includes(answer.weather)) score += WEATHER_POINT;
  if (menu.tags.includes(answer.mood)) score += MOOD_POINT;
  return score;
}

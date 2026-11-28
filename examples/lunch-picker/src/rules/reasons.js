// 왜 이 메뉴를 골랐는지 사람 말 한 문장으로 바꾼다.
const WEATHER_WORD = { sunny: '맑은 날', rainy: '비 오는 날', cold: '추운 날', hot: '더운 날' };
const MOOD_WORD = { normal: '평범한 기분', tired: '피곤한 날', happy: '신나는 날' };

export function explain(choice, answer) {
  if (!choice) return '';
  const parts = [];
  if (choice.tags.includes(answer.weather)) parts.push(WEATHER_WORD[answer.weather]);
  if (choice.tags.includes(answer.mood)) parts.push(MOOD_WORD[answer.mood]);
  if (parts.length === 0) return `예산 안에서 가장 무난한 메뉴예요.`;
  return `${parts.join('이고 ')}에 잘 어울려요.`;
}

// 사용자가 고른 날씨·기분·예산을 읽어 「질문지」 한 장으로 만든다.
export function readForm(form) {
  const data = new FormData(form);
  return {
    weather: data.get('weather'),
    mood: data.get('mood'),
    budget: Number(data.get('budget')) || 0,
  };
}

// 처음 열었을 때 예산 칸에 기본값을 채운다.
export function fillDefaults(form, settings) {
  form.elements.budget.value = settings.budget;
}

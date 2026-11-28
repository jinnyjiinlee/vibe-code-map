// 최근에 먹은 메뉴 목록을 그린다.
export function renderHistory(list, recent) {
  list.innerHTML = recent.length
    ? recent.map((name) => `<li>${name}</li>`).join('')
    : '<li>아직 기록이 없어요</li>';
}

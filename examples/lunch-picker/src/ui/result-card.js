// 고른 메뉴와 이유를 카드 한 장으로 보여 준다.
export function renderResult(box, choice, reason) {
  if (!choice) {
    box.innerHTML = '<h3>예산 안에 맞는 메뉴가 없어요</h3><p>예산을 조금 올려 보세요.</p>';
  } else {
    box.innerHTML = `<h3>${choice.name}</h3><p>${reason}</p><p>${choice.price.toLocaleString()}원</p>`;
  }
  box.hidden = false;
}

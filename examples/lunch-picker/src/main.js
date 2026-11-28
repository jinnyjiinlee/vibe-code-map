// 앱 시작점: 화면이 열리면 버튼과 기능을 이어 준다.
import { readForm, fillDefaults } from './ui/form.js';
import { renderResult } from './ui/result-card.js';
import { renderHistory } from './ui/history-list.js';
import { pickMenu } from './rules/pick.js';
import { explain } from './rules/reasons.js';
import { loadRecent, saveMeal } from './store/history.js';
import { loadSettings } from './store/settings.js';

const form = document.getElementById('ask');
fillDefaults(form, loadSettings());
renderHistory(document.getElementById('history'), loadRecent());

form.addEventListener('submit', (event) => {
  event.preventDefault();
  const answer = readForm(form);
  const recent = loadRecent();
  const choice = pickMenu(answer, recent);
  renderResult(document.getElementById('result'), choice, explain(choice, answer));
  if (choice) saveMeal(choice.name);
  renderHistory(document.getElementById('history'), loadRecent());
});

// 먹은 메뉴 기록을 브라우저 안 작은 메모장(localStorage)에 남긴다.
const KEY = 'lunch-history';
const MAX = 10;

export function loadRecent(storage = globalThis.localStorage) {
  try {
    return JSON.parse(storage.getItem(KEY)) || [];
  } catch {
    return [];
  }
}

export function saveMeal(name, storage = globalThis.localStorage) {
  const next = [name, ...loadRecent(storage)].slice(0, MAX);
  storage.setItem(KEY, JSON.stringify(next));
  return next;
}

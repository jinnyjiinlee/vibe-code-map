// 처음 열었을 때 쓰는 기본값.
export const DEFAULT_BUDGET = 10000;

export function loadSettings() {
  return { budget: DEFAULT_BUDGET };
}

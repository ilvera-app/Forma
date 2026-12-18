// MUST REFUSE: answers depend on the machine's language settings (locale)
export function sortNames(names: string[]): string[] {
  return [...names].sort((a, b) => a.localeCompare(b));
}

export function formatCount(n: number): string {
  return n.toLocaleString();
}

export function upperTr(s: string): string {
  return s.toLocaleUpperCase();
}

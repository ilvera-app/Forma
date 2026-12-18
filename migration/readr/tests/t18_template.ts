// template strings and optional parameters
const DEFAULT_NAME = 'friend';

export function greet(name?: string, excited: boolean = false): string {
  const n = name && name.trim() ? name.trim() : DEFAULT_NAME;
  return `Hello, ${n}${excited ? '!' : '.'}`;
}

export function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? '' : 's'}`;
}

export function joinList(items: string[], conj: string = 'and'): string {
  if (items.length === 0) return '';
  if (items.length === 1) return items[0];
  if (items.length === 2) return `${items[0]} ${conj} ${items[1]}`;
  return items.slice(0, -1).join(', ') + `, ${conj} ` + items[items.length - 1];
}

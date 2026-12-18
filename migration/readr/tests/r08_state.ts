// MUST REFUSE: answers depend on earlier calls (module state)
let counter = 0;
export function nextId(): number {
  counter += 1;
  return counter;
}

const seen = { names: [] as string[] };
export function isFirstTime(name: string): boolean {
  if (seen.names.indexOf(name) >= 0) return false;
  seen.names[seen.names.length] = name;
  return true;
}

const stats = { calls: 0 };
export function tagged(s: string): string {
  stats.calls++;
  return s + '#' + stats.calls;
}

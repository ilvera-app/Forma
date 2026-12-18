// a cache inside the module whose answers never depend on earlier calls (keys are the exact input text): must be recorded
const cache = new Map<string, string>();

function compute(s: string): string {
  let out = '';
  for (let i = s.length - 1; i >= 0; i--) out += s[i] === ' ' ? '_' : s[i];
  return out;
}

export function reversedKey(s: string): string {
  const hit = cache.get(s);
  if (hit !== undefined) return hit;
  const v = compute(s);
  cache.set(s, v);
  return v;
}

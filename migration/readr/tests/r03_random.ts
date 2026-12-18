// MUST REFUSE: random numbers
function rnd(n: number): number { return Math.floor(Math.random() * n); }

export function shuffle(a: number[]): number[] {
  const b = a.slice();
  for (let i = b.length - 1; i > 0; i--) { const j = rnd(i + 1); [b[i], b[j]] = [b[j], b[i]]; }
  return b;
}

export function rollDie(): number { return rnd(6) + 1; }

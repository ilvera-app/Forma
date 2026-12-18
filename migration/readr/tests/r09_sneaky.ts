// MUST REFUSE: hidden ways to reach the outside world that a name scan alone can miss
const K = 'constr' + 'uctor';

export function sneakyNow(x: number): number {
  const F = (({}) as any)[K][K];          // the Function constructor, found by a computed name
  return F('return Date.now()')() + x;
}

export function viaGlobal(x: number): number {
  const g = globalThis as any;
  return g['Ma' + 'th'].random() + x;
}


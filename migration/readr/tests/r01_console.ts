// MUST REFUSE logged(): an internal helper writes to the console. pureAdd() in the same module must still be recorded.
function log(msg: string): void {
  console.log('[app] ' + msg);
}

export function logged(x: number): number {
  log('called with ' + x);
  return x * 2;
}

export function pureAdd(a: number, b: number): number {
  return a + b;
}

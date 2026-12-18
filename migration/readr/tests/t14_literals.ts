// string literal types
export type Dir = 'N' | 'E' | 'S' | 'W';
const ORDER: Dir[] = ['N', 'E', 'S', 'W'];

export function turn(d: Dir, right: boolean): Dir {
  const i = ORDER.indexOf(d);
  return ORDER[(i + (right ? 1 : 3)) % 4];
}

export function opposite(d: Dir): Dir {
  return turn(turn(d, true), true);
}

export type Level = 'debug' | 'info' | 'warn' | 'error';
const RANK: Record<Level, number> = { debug: 0, info: 1, warn: 2, error: 3 };

export function shouldLog(level: Level, min: Level): boolean {
  return RANK[level] >= RANK[min];
}

export function step(d: Dir, x: number, y: number): [number, number] {
  switch (d) {
    case 'N': return [x, y - 1];
    case 'S': return [x, y + 1];
    case 'E': return [x + 1, y];
    case 'W': return [x - 1, y];
  }
}

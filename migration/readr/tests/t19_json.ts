// JSON text in and out
export interface Point { x: number; y: number; label?: string; }

export function toJson(p: Point): string {
  return JSON.stringify(p);
}

export function parseNumberOr(s: string, d: number): number {
  try {
    const v = JSON.parse(s);
    return typeof v === 'number' ? v : d;
  } catch {
    return d;
  }
}

export function quote(s: string): string {
  return JSON.stringify(s);
}

// null, undefined, optional chaining
export interface Address { city?: string; zip?: string | null; }
export interface Person { name: string; address?: Address | null; }

export function cityOf(p: Person): string {
  return p.address?.city ?? 'unknown';
}

export function zipOrNull(p: Person): string | null {
  const z = p.address?.zip;
  return z === undefined ? null : z;
}

export function defaultTo(x: number | null | undefined, d: number): number {
  return x ?? d;
}

export function orDefault(x: number | null | undefined, d: number): number {
  return x || d;
}

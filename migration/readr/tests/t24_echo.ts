// identity functions: used to check that values survive the wish file and the Python driver exactly
export function echoNum(x: number): number { return x; }
export function echoStr(s: string): string { return s; }
export function echoList(a: (number | string | boolean | null)[]): (number | string | boolean | null)[] { return a; }
export function echoRec(r: { a: number; b?: string; c: boolean[] }): { a: number; b?: string; c: boolean[] } { return r; }
export function negate(x: number): number { return -x; }

export function area(w: number, h: number): number { return w * h; }
export function pct(done: number, total: number): number { return total > 0 ? Math.round(done / total * 100) : 0; }
export function clampIt(x: number, lo: number, hi: number): number { return Math.min(Math.max(x, lo), hi); }
export function isBig(x: number): boolean { return x > 1000 && x < 1e9; }

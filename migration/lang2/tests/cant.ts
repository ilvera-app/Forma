// Functions the lang2 lifter must REFUSE (visible "can't"), never lift wrongly.
export function cPow(x: number): number { return Math.pow(x, 2); }
export function cLog(x: number): number { return Math.log(x); }
export function cBoolArg(b: boolean): number { return Math.floor(b as any); }
export function cTwoArgs(x: number): number { return (Math.floor as any)(x, 1); }
export function cNoArg(x: number): number { return (Math.floor as any)() + x; }
export function cSpread(x: number): number { return Math.max(...[x]); }
export function cShadow(Math: number, x: number): number { return Math.floor(x); }
export function cShadow2(x: number): number { const Math = x; return Math.floor(x); }
export function cOptional(x: number): number { return Math.floor?.(x); }
export function cOther(x: number): number { return parseInt(x as any); }
export function cMethodValue(x: number): number { const f = Math.floor; return f(x); }
export function cPI(x: number): number { return Math.PI * x; }
export function cRandom(x: number): number { return Math.random() * x; }
export function cTwoArgsDirect(x: number): number { return Math.floor(x, 1); }

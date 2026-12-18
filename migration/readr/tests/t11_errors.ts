// thrown errors are part of the behaviour
class ValidationError extends Error {
  constructor(msg: string) { super(msg); this.name = 'ValidationError'; }
}

export function divide(a: number, b: number): number {
  if (b === 0) throw new Error('division by zero');
  return a / b;
}

export function parsePositive(s: string): number {
  const n = Number(s);
  if (Number.isNaN(n)) throw new TypeError('not a number: ' + s);
  if (n <= 0) throw new RangeError('not positive: ' + n);
  return n;
}

export function requireName(u: { name: string } | null): string {
  return u!.name.toUpperCase();
}

export function checkAge(age: number): string {
  if (!Number.isInteger(age)) throw new ValidationError('age must be whole');
  if (age < 0 || age > 150) throw new ValidationError(`age out of range: ${age}`);
  return age >= 18 ? 'adult' : 'minor';
}

export function repeatText(s: string, n: number): string {
  return s.repeat(n);
}

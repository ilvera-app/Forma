export const TAX_RATE = 0.21;

export function cents(x: number): number {
  return Math.round(x * 100);
}

export function fromCents(c: number): number {
  return c / 100;
}

export function withTax(x: number): number {
  return fromCents(cents(x * (1 + TAX_RATE)));
}

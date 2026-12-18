import { cents, fromCents, withTax } from './money';

export interface Item { sku: string; price: number; qty: number; }
export interface Cart { items: Item[]; coupon?: string; }

const COUPONS: { code: string; percent: number }[] = [{ code: 'SAVE10', percent: 10 }, { code: 'HALF', percent: 50 }];

export function lineTotal(it: Item): number {
  if (it.qty <= 0 || !Number.isInteger(it.qty)) return 0;
  return fromCents(cents(it.price) * it.qty);
}

export function applyCoupon(total: number, code: string | undefined): number {
  if (code === undefined) return total;
  const c = COUPONS.find(k => k.code === code.toUpperCase());
  if (!c) return total;
  return fromCents(Math.round(cents(total) * (100 - c.percent) / 100));
}

export function cartTotal(cart: Cart): number {
  let sum = 0;
  for (const it of cart.items) sum += lineTotal(it);
  return withTax(applyCoupon(sum, cart.coupon));
}

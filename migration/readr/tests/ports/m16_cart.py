"""Hand-written Python port of the folder module tests/m16_cart (one Python file; structure is free)."""
from jsnum import js_round, is_integer

TAX_RATE = 0.21
COUPONS = {'SAVE10': 10, 'HALF': 50}


def _cents(x):
    return js_round(x * 100)


def _from_cents(c):
    return c / 100


def _with_tax(x):
    return _from_cents(_cents(x * (1 + TAX_RATE)))


def line_total(it):
    if it['qty'] <= 0 or not is_integer(it['qty']):
        return 0.0
    return _from_cents(_cents(it['price']) * it['qty'])


def apply_coupon(total, code):
    if code is None:
        return total
    p = COUPONS.get(code.upper())
    if p is None:
        return total
    return _from_cents(js_round(_cents(total) * (100 - p) / 100))


def cart_total(cart):
    s = 0.0
    for it in cart['items']:
        s += line_total(it)
    return _with_tax(apply_coupon(s, cart.get('coupon')))

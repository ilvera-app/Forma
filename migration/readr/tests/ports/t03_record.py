"""Hand-written Python port of tests/t03_record.ts (records are dicts; a missing optional field is a missing key)."""
import re
from jsnum import js_trim, JS_WS

ANON = 'anonymous'
_WS_RUN = re.compile('[' + re.escape(JS_WS) + ']+')


def _clean_name(n):
    return _WS_RUN.sub(' ', js_trim(n))


def display_name(u):
    n = _clean_name(u['name'])
    if n == '':
        return u['email'] if u.get('email') else ANON
    return n if u['active'] else n + ' (inactive)'


def normalize_user(u):
    out = {'id': u['id'], 'name': _clean_name(u['name']), 'active': u['active']}
    if u.get('email') is not None:
        out['email'] = u['email'].lower()
    return out


def deactivate(u):
    u['active'] = False


def find_by_id(users, id):  # noqa: A002
    for u in users:
        if u['id'] == id:
            return u
    return None


def count_active(users):
    return len([u for u in users if u['active']])

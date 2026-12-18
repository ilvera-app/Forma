"""MUST-FAIL control: Python strip() and \s are not JavaScript trim() and \s."""
import re
ANON = 'anonymous'


def _clean(n):
    return re.sub(r'\s+', ' ', n.strip())


def display_name(u):
    n = _clean(u['name'])
    if n == '':
        return u['email'] if u.get('email') else ANON
    return n if u['active'] else n + ' (inactive)'


def normalize_user(u):
    out = {'id': u['id'], 'name': _clean(u['name']), 'active': u['active']}
    if u.get('email') is not None:
        out['email'] = u['email'].lower()
    return out


def deactivate(u):
    u['active'] = False


def find_by_id(users, id):  # noqa: A002
    return next((u for u in users if u['id'] == id), None)


def count_active(users):
    return len([u for u in users if u['active']])

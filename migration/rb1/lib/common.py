import json, os, numpy as np
import m16lib as L
from sorts import UMEM, ANYKEY
HERE = os.path.dirname(os.path.abspath(__file__))
W1 = os.path.dirname(HERE)
DATA = os.environ.get('G2DATA', os.path.join(W1, 'data'))
def load_vocab(path=None):
    d = json.load(open(path or os.environ.get('W2_VOCAB') or os.path.join(W1, 'data', 'vocab', 'vocab.json')))
    for k in d['types']: L.regk(k)
    voc = L.Vocab(d['recs'], d['elems'], d['unions']); L.set_vocab(voc); return voc

def idle():
    try:
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
    except Exception: pass

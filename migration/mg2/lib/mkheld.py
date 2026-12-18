"""mkheld.py TRAIN.pkl HELD_RAW.pkl OUT.pkl : keep only held items whose program (tree + scope) is NOT in the training set"""
import sys, pickle, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('W2_VOCAB', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/w2/data/vocab/vocab_w2.json'))
import m16lib as L, common
common.load_vocab()
tr = pickle.load(open(sys.argv[1], 'rb')); held = pickle.load(open(sys.argv[2], 'rb'))
key = lambda it: L.show(it['tree']) + str(it['scope'])
seen = set(key(i) for i in tr); out = []; hs = set()
for it in held:
    k = key(it)
    if k in seen or k in hs: continue
    hs.add(k); out.append(it)
pickle.dump(out, open(sys.argv[3], 'wb')); print('held kept', len(out), 'of', len(held), '; train', len(tr))

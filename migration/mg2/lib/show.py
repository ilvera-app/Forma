import sys, json, glob, os
for f in sys.argv[1:]:
    for fn in sorted(glob.glob(f)):
        for l in open(fn):
            if l.startswith('FINAL'):
                d = json.loads(l[6:]); h = d['held']
                print(os.path.basename(fn), 'loss %.3f acc %.3f' % (h['loss'], h['acc']), [round(h['loss_b%d' % b], 3) for b in range(4)], 'params', d['params'], 'items', d['items'], 'steps', d['steps'], 'secs', round(d['train_secs']))

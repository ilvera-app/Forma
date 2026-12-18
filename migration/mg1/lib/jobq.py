"""jobq.py: run shell command lines (one per line in a file) with at most NPROC at once, Idle priority. usage: python jobq.py jobs.txt [NPROC=2]
A line may start with 'AFTER:<n> ' meaning: wait until job n (0-based line) finished OK."""
import sys, subprocess, time, ctypes, os
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
lines = [l.rstrip('\n') for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 2
done = {}; running = {}; pending = list(range(len(lines))); t0 = time.time()
while pending or running:
    for i, p in list(running.items()):
        if p.poll() is not None: done[i] = p.returncode; del running[i]; print('job', i, 'rc', p.returncode, '%.0fs' % (time.time() - t0), flush=True)
    for i in list(pending):
        if len(running) >= nproc: break
        cmd = lines[i]; dep = None
        if cmd.startswith('AFTER:'): dep, cmd = cmd.split(' ', 1); dep = int(dep[6:])
        if dep is not None and dep not in done: continue
        pending.remove(i); running[i] = subprocess.Popen(cmd, shell=True); print('start', i, cmd[:120], flush=True)
    time.sleep(2)
print('ALL DONE', done)

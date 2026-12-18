# K1 knowledge farm: design (PROPOSAL; the PyPI part below is built and was run, the rest is not)

## Loop (one round = one chunk of ~60 sources)
1. PICK next unseen sources (rank list on disk; checkpoint file chunks.done; safe to stop any time, safe to run twice).
2. FETCH (rate limited: 4 threads, 0.15 s pause, generic user-agent, no personal data). Package files are unzipped only (no install, no setup.py, no scripts). Size caps per wheel (4 MB) and per round. Stop at 6 GB total or disk C < 20 GB.
3. EXTRACT runnable units statically (python: ast closure of same-module helpers + stdlib imports; JS: night4 closure.js).
4. RUN in the sandbox (python: -I -S -B, cleared env, audit hook blocks writes / reads outside the package / sockets / ctypes / subprocess, Windows job object = 1 process + 1.5 GB cap, Idle priority, watchdog kills stuck calls; JS: node --permission).
5. FINGERPRINT the answers on the SAME 1,863 probe inputs, same serializer (so languages are comparable). VERIFY unit = original on all inputs. Quality gate: >= 20 non-error answers and >= 3 distinct answers, deterministic.
6. DEDUPE by behaviour (hash of the whole vector, across all rounds and sources).
7. STORE only: unit text (<= 6 KB), fingerprint row, package, version, licence, author, repo, dependency names. Delete the downloads (scratch).
8. RATCHET: re-measure the 240 held-out targets (strict removal) on old + all new memory. Appends one line to ratchet.log. ALERT if (a) old-only control is not 62/240 (+-4), (b) shuffled-example control > 5, (c) the rebuilt count with ALL memory is lower than the last run (a drop), (d) any newly rebuilt target fails the hand check (list printed with sources).
9. Weekly: rebuild the plot (units vs rebuilt) and print the last-doubling gain.

## What runs on this PC by itself
- A Windows scheduled task (proposal, not created: needs the owner's yes) "K1 farm": at logon and every 4 h run `python farm/farm.py 6 60` at Idle priority (about 20 minutes of work), then `python farm/ratchet.py` (about 3 minutes). Nothing else.
- Start by hand: `python fork_az/guided/k1/farm/farm.py 45 60`. Stop: create the empty file `fork_az/guided/k1/STOP` (the farm ends after the current round), or close the window. Resume = start again.
- Never more than 2 processes (farm + one sandbox worker), 1.5 GB per worker.

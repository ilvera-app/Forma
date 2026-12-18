time: 2026-11-27T18:07:33.842Z
source: agent-a042a0db49a02c9bc.jsonl
(helper output, saved verbatim; not owner text)

## TP1 (Track A) update: still blocked. This is a short update, not a repeat of the first report.

I waited about 2 more hours as asked. The extraction job (PID 38160, Idle priority) is still alive but starved. It is at 400 of 674 texts and gets about 20 CPU-seconds per 10 minutes. The cause is still the 3 ngeohash test processes (PIDs 43932, 41668, 53548) running at Normal priority, with one more `one_ngeohash_encode_int` (PID 13068) seen earlier. They have each run for hours. tp1/data/emb_qwen05.npy does not exist, so no probe, stripping, transplant or CPU-cost numbers exist. All PASS_LINES are NOT MEASURED. The earlier report (files, re-run commands, limits, TP2 encoder note) still stands.

To continue, one of these is needed:
- Those hung ngeohash processes get killed (they are not mine, so I did not touch them), or
- tp1 jobs are allowed BelowNormal priority. Earlier the job ran about 40 times faster at that level while total load stayed about 60%, and the cpu_guard would have to skip tp1 jobs.

After that the extraction needs roughly 10 to 20 more minutes of normal CPU, and the full plan about 1 hour more. To resume, re-run the job as in my first report's Re-run section. The job at PID 38160 can be left to finish or stopped.

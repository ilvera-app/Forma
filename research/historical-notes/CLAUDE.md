# CLAUDE.md: the AI project (world model for software changes)

START HERE: STATE.md (everything tried + current architecture + numbers, 2026-12-05).

READ worldmodel/VISION.md FIRST (esp. section 4b DRIFT 2), then worldmodel/MODEL.md (the model being built: thinks in concepts and proofs). (the owner's core vision; it wins over other files; raw chat in worldmodel/CHAT_VISION_2026-11.md). The built sequential model in model/ drifted from it: do not keep polishing it.
THEN READ HANDOVER.md. It has everything: goal, how to talk to the owner, what exists, results, files, next steps.

## How to answer the owner (hard rules)
- Owner has ADHD and dysphasia. Very short, plain words, no jargon. At most ONE simple question at a time.
- Send a short status message every few minutes during long work (silence is the thing he dislikes most).
- Plain honesty. Proven results must be "just correct, no caveats or buts". "Partly" is not an answer he accepts. Label anything untested as a proposal. Never invent designs silently.
- Do not make rules for every part of computer science ("or we write a brute-force program instead of AI"). Too much jargon is bad.
- One small part at a time. Do not spend his money (GPU rental) or touch his other machines without his clear yes.
- Do not claim background jobs survive when you stop replying; stay in the turn or tell him.
- Every number comes from a script that can be wrong too: look at examples before believing a number.

## Hard rules for the other project on this PC
- "Ilvera OS" (Desktop\Ilvera OS) and the laptop "ilvera" are a SEPARATE project with its own CLAUDE.md. Never reboot/deploy it, never change its image, never read secrets. Read-only looks only.

## Paths
Folders keep their old names under this folder (worldmodel, work, model, v1_package, slice, toyworld, tsmeasure). Old scripts use absolute /home/claude/... paths and NODE_PATH=/home/claude/tsmeasure/tools/node_modules: replace the prefix with this folder (see HANDOVER.md section 8).

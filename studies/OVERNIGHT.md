# Eight-hour training run

The owner requested an eight-hour local run after the prototype. This is a timed research experiment with an independent decision at the end. The [earlier release conditions](../PLAN.md) remain. No automatic promotion. The runtime weights, project files and final evaluation remain outside the trainer's write set.

## Before the start

Freeze the working build, shared input basis and first parent. Use all 11 questions in the [common learner](COMMON.md), starting from the same shared parent for both competitors. Use CPU, one numerical thread and low process priority. Keep model exports readable by the normal runtime. Use exactly the checksummed training banks. Set aside a deterministic subset of their own groups as an internal progress measure. The parent previously saw them. They can guide candidate selection only and cannot count as an independent score.

## Practice

Alternate equal numbers of updates for a student and a uniform practice control. Both use the same questions, batch sizes, loss, optimizer, restart policy and fresh practice generator. Preserve different initial task weights already used in fitting. The teacher emphasizes failures and uncertain comparisons within the training pool. Generate fresh, bounded exercises by composing available operations on invented inputs. Obtain their targets from exact execution, including the later outcomes of competing implementations. Never ask a language model to label its own output. These controlled exercises cannot qualify a release.

Use short blocks of practice with optimizer restarts and a conservative learning rate to reduce drift on a small corpus. At each block measure the mean squared probability error on the internal monitor, with a penalty for the worst capability loss. A challenger earns a parent role only on that internal measure. Restart periodically from the archived parent. Keep the best updated model from each strategy even if it is worse than the archived parent. Save both tracks, step and lesson counts, training diagnostics and the elapsed budget at recoverable block boundaries. Use a monotonic timer for 28,800 seconds of the training process including exercise generation, monitors and checkpoints. Exclude setup, smoke tests, interrupted intervals between processes and external scoring.

## After freezing both candidates

Use the existing separate development judge only after training. Verify group separation. Compare all questions, splitting preferences by domain. Require a positive paired 95% resampling interval against the parent and equal-step control, with no capability becoming worse against the parent, as for the original judge. Replay the 161 supported ordinary coding requests with identical settings for each frozen model. Check new failures as well as successes. A lower training loss or a higher score after repeated access to an archive cannot certify new general capability. Keep all three results available regardless of outcome.

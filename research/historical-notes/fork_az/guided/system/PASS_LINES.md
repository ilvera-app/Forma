# SYS1 pass lines (written BEFORE any result, 2026-12-08)
Setup: wish = target name words + 10 given examples (noise as the human), then up to 13 asked questions + 3 checks. Human noise 0/10/20% wrong, 10% "don't know". Memory = full 12.3k with strict removal. Judge = unseen test inputs.
E1 (T1, noise 0%): end-to-end success >= 39.2% (twin+vote alone) with the paired 95% interval of (system - twin+vote) above 0; wrong-commit rate <= 5% of wishes.
E2 (T1, noise 10%): success >= 35%, wrong-commit <= 5%.
E3 verification tier removes >= 90% of the wrong commits (wrong commits no-verify vs full, T1+T2, noise 10%).
E4 honest nothing-fits: on wishes where NO allowed piece is correct (unsolvable), the system says "nothing fits" in >= 80% (intg1 got 61-70%).
E5 each ablation (no questions / no picker / no verification / no landscape classes / no name words / no trust gate): paired interval of (full - ablation) on success OR on wrong-commit; a component "matters" only if the interval excludes 0. Report the ones that do not.
E6 learning loop: >= 3 rounds, <= 25 min each; ratchet keep rule: keep a round if paired lower bound of change on T1+T2 > -1.0 point and regression set (previously solved) loses nothing beyond false-friend noise (<= 3 targets).  Success on T1 at the last round >= first round + 2 points with interval above 0, else "no learning gain" (outside ingestion only counts as AID).
Oracle ceiling: T1 45.8%. Controls: shuffled-example control (answers from another target) must give <= 2% success; leak test: score with the target's own label deleted must not change success by more than 0.5 points.
Never round a failure into a pass.

# Camaro doctrine v1.0 — locked 2026-12-19

Owner-approved principles for Miljontrav/Camaro.

1. Predict winners independently of betting popularity. Market shares, odds and market-derived proxies must not influence feature scores, model weights, ranking, calibration inputs, selection of singles or coverage allocation.
2. No bonus or penalty for being a favorite or outsider. Treat all horses symmetrically.
3. Select singles and coverage using independent model estimates and the explicit user-supplied budget and row price. The eventual objective is maximizing the estimated probability of all legs correct, not payout or expected monetary return. Until independently validated probability calibration exists, describe the existing ordinal objective as a research surrogate, never a probability.
4. Market data may be retained separately for external benchmark comparisons and retrospective evaluation only; never feed it back into selection or tune weights to reproduce market rankings.
5. Use only evidence available before the race cutoff. Missing information must remain explicit; do not fabricate observations.
6. Evaluate all races, not just successful outsiders. Freeze candidate configurations before chronological holdout evaluation. Do not tune to the Halmstad race 3 winner or any isolated outcome.
7. Prioritize data completeness, chronological validation, calibration and reproducibility. A single correct outsider does not establish predictive advantage.
8. Keep budget configurable. No automatic budget escalation or wagering.

Changes to these principles require explicit owner approval. Implementation status: existing rank-based premiere constructor is market-independent; calibrated probability optimization and comprehensive enforcement tests remain future work.

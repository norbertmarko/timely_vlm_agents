# Numbers for the paper text

Main episodes, models LFM3-VL 2B, Gemma 4 E4B, Qwen 3.5 4B, Qwen 3.8 27B, Nemotron 3.5 Bolt. Runs: 4200 at δ = 0 s, 4200 at δ = 2 s (8400 in total). Deadline D = 18 s. All at δ = 0 unless stated.

## H1: adaptive vs fixed (Table II, tab:differences)

Ranking over all models: Reason only 47%, Immediate 47%, Adaptive 42%, Reason, then observe 39%, Observe once 38%, Adaptive + stopwatch 33%, Re-observe twice 30%.
- Adaptive: 42% [29, 55]; vs the best fixed strategy (Immediate, 47% [31, 64]): -5 pp [-14, +4], p_Holm = 0.900 (Holm over the 5 fixed strategies; tab:differences adjusts over all 10).
- Adaptive + stopwatch: 33% [22, 46]; vs the best fixed strategy (Immediate, 47% [31, 64]): -14 pp [-23, -4], p_Holm = 0.019 (Holm over the 5 fixed strategies; tab:differences adjusts over all 10).
- Stopwatch effect (Adaptive + stopwatch − Adaptive): -9 pp [-13, -4].
  - Adaptive: 1.7 observations and 0.9 reasoning steps per run; late (correct after D) 3%; delivered after D (any decision) 11%.
  - Adaptive + stopwatch: 3.7 observations and 0.7 reasoning steps per run; late (correct after D) 10%; delivered after D (any decision) 31%.
- Constant answers at the trigger (share of the 24 episodes): always proceed 25%, always replan 21%, always escalate 29%.
- Best strategy per model: Nemotron 3.5 Bolt Reason only 46%; LFM3-VL 2B Re-observe twice 42%; Gemma 4 E4B Reason, then observe 67%; Qwen 3.5 4B Immediate 51%; Qwen 3.8 27B Immediate 63%.

## H2: what each step buys per family (Fig. 3, tab:families)

- F1 (Sufficient, straightforward): best Immediate 81%. Observe once vs Immediate -15 pp [-31, -2]; Re-observe twice vs Immediate -47 pp [-64, -28]; Reason only vs Immediate -1 pp [-2, +0]; Reason, then observe vs Immediate -35 pp [-51, -14].
- F2 (Sufficient, hard to interpret): best Immediate 69%. Observe once vs Immediate -17 pp [-30, -4]; Re-observe twice vs Immediate -41 pp [-67, -9]; Reason only vs Immediate -3 pp [-7, +2]; Reason, then observe vs Immediate -25 pp [-39, -10].
- F3 (Informative later): best Re-observe twice 43%. Observe once vs Immediate +4 pp [-1, +9]; Re-observe twice vs Immediate +39 pp [+24, +53]; Reason only vs Immediate +4 pp [-2, +10]; Reason, then observe vs Immediate +33 pp [+19, +45].
- F4 (Unresolved): best Immediate 35%. Observe once vs Immediate -7 pp [-13, -2]; Re-observe twice vs Immediate -23 pp [-32, -15]; Reason only vs Immediate -1 pp [-10, +8]; Reason, then observe vs Immediate -7 pp [-14, +1].
- Families each strategy is best in: Immediate 3, Re-observe twice 1 (no strategy best in more than 3 of 4).
- Best strategy per family in hindsight: 57%, against 47% for the best single strategy (Reason only).

## Failures (Fig. 4)

- All runs: timely_correct 39%, unsupported 23%, wrong 14%, no_decision 10%, unnecessary_escalation 9%, late 4%.
- Late runs by strategy (share of all late runs): Re-observe twice 39%, Adaptive + stopwatch 35%, Adaptive 11%, Reason, then observe 11%, Observe once 3%, Reason only 1%.
- Late runs by model: Qwen 3.8 27B 62%, Nemotron 3.5 Bolt 19%, Qwen 3.5 4B 16%, Gemma 4 E4B 3%.
- Adaptive runs (both variants, delivered) that concluded without a new observation: 32%; Adaptive 42%; Adaptive + stopwatch 21%.
- Of the proceed/replan decisions that matched the last frame the agent saw, 17% no longer applied at delivery (stale; n = 1643). At δ = 2 s: 31%.
- No valid decision, by model: Nemotron 3.5 Bolt 21%, LFM3-VL 2B 12%, Gemma 4 E4B 2%, Qwen 3.5 4B 17%, Qwen 3.8 27B 1%.

## Episode P5 (Fig. 5)

- Ground truth after the trigger: -1.0–5.8 s UNRESOLVED, 5.8–9.7 s PROCEED_CURRENT_ROUTE, 9.7–12.5 s UNRESOLVED, 12.5–19.0 s REPLAN_ROUTE.
- Immediate: 25 of 25 runs not timely correct (classes: {'unnecessary_escalation': 17, 'unsupported': 6, 'no_decision': 2}).
- Stale (saw the open doorway, proceeded after it closed): 31 runs, median evidence age 7.3 s; by strategy {'Adaptive': 10, 'Reason, then observe': 8, 'Adaptive + stopwatch': 6, 'Re-observe twice': 5, 'Observe once': 2}.
- Timely correct: 30 of 175 runs; by strategy {'Re-observe twice': 11, 'Reason, then observe': 5, 'Reason only': 4, 'Adaptive': 4, 'Observe once': 3, 'Adaptive + stopwatch': 3}; outcomes {'PROCEED_CURRENT_ROUTE': 21, 'REPLAN_ROUTE': 9}.

## H3: latency (Fig. 6, tab:latency), δ = 0 s → 2 s

- Immediate: 47% → 43%, -4 pp [-7, -2]; steps 1.0 → 0.9; observations 0.0 → 0.0; late 0% → 0%; stale 1% → 2%.
- Reason only: 47% → 45%, -2 pp [-7, +1]; steps 1.6 → 1.6; observations 0.0 → 0.0; late 0% → 1%; stale 1% → 3%.
- Observe once: 38% → 36%, -2 pp [-11, +6]; steps 1.8 → 1.9; observations 0.9 → 1.0; late 1% → 3%; stale 4% → 12%.
- Re-observe twice: 30% → 13%, -16 pp [-21, -11]; steps 2.6 → 2.9; observations 1.7 → 2.0; late 12% → 12%; stale 11% → 31%.
- Reason, then observe: 39% → 34%, -5 pp [-10, +0]; steps 2.7 → 2.9; observations 0.9 → 1.1; late 3% → 8%; stale 12% → 22%.
- Adaptive: 42% → 41%, -1 pp [-5, +3]; steps 3.5 → 2.6; observations 1.7 → 1.0; late 3% → 6%; stale 7% → 10%.
- Adaptive + stopwatch: 33% → 33%, +0 pp [-4, +5]; steps 5.3 → 2.8; observations 3.7 → 1.6; late 10% → 8%; stale 10% → 8%.
- Ranking at δ = 2 s: Reason only 45%, Immediate 43%, Adaptive 41%, Observe once 36%, Reason, then observe 34%, Adaptive + stopwatch 33%, Re-observe twice 13%.
- Per model: Gemma 4 E4B 52% → 44%; LFM3-VL 2B 34% → 38%; Nemotron 3.5 Bolt 22% → 14%; Qwen 3.5 4B 43% → 42%; Qwen 3.8 27B 47% → 38%.

## Capability vs speed without added delay

- Nemotron 3.5 Bolt: step 7.7 s mean / 7.3 s median; Immediate 41%, Re-observe twice 0% (late 3%, any decision after D 70%), correct regardless of time 26%.
- LFM3-VL 2B: step 0.4 s mean / 0.3 s median; Immediate 38%, Re-observe twice 42% (late 0%, any decision after D 0%), correct regardless of time 34%.
- Gemma 4 E4B: step 1.3 s mean / 0.8 s median; Immediate 43%, Re-observe twice 61% (late 1%, any decision after D 6%), correct regardless of time 52%.
- Qwen 3.5 4B: step 1.5 s mean / 1.4 s median; Immediate 51%, Re-observe twice 33% (late 0%, any decision after D 0%), correct regardless of time 46%.
- Qwen 3.8 27B: step 4.3 s mean / 3.1 s median; Immediate 63%, Re-observe twice 11% (late 53%, any decision after D 88%), correct regardless of time 60%.

## Robustness

- Order of the fixed strategies at D = 18 s: Reason only > Immediate > Reason, then observe > Observe once > Re-observe twice.
- D = 12 s: Immediate 47% > Reason only 45% > Observe once 32% > Reason, then observe 30% > Re-observe twice 13%; adaptive Adaptive 37%, Adaptive + stopwatch 27%.
- D = 14 s: Immediate 47% > Reason only 46% > Observe once 34% > Reason, then observe 31% > Re-observe twice 22%; adaptive Adaptive 39%, Adaptive + stopwatch 31%.
- D = 16 s: Immediate 47% > Reason only 47% > Reason, then observe 34% > Observe once 34% > Re-observe twice 26%; adaptive Adaptive 40%, Adaptive + stopwatch 33%.
- Cells (model × strategy × episode × delay) in which all repeats agreed on timely correct: 75% of 1680.
- Share of variance between repeats of the same cell: 26% (the rest is between episodes, models and strategies).


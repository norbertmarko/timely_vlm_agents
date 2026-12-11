"""The numbers the paper's text quotes, one section per paragraph of the draft (results/numbers.md).

Every value is computed from the scored runs here, so the text can be filled in by copying and
updated by rebuilding. Percentages are of runs unless stated; differences are percentage points
with 95% episode-bootstrap CIs (stats.paired_difference).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .ground_truth import Episode
from .scoring import constant_answers, score
from .stats import cluster_bootstrap_mean, holm, paired_difference

SHORTER_DEADLINES_S = (12.0, 14.0, 16.0)


def _p(value: float) -> str:
    return "–" if pd.isna(value) else f"{100 * value:.0f}%"


def _pp(r: dict) -> str:
    if pd.isna(r["diff"]):
        return "–"
    return f"{100 * r['diff']:+.0f} pp [{100 * r['low']:+.0f}, {100 * r['high']:+.0f}]"


def _ci(runs: pd.DataFrame, cfg: Config) -> str:
    low, high = cluster_bootstrap_mean(runs, "timely_correct", "episode", cfg.resamples, cfg.seed)
    return f"{100 * runs['timely_correct'].mean():.0f}% [{100 * low:.0f}, {100 * high:.0f}]"


def _diff(s: pd.DataFrame, cfg: Config, column: str, a, b) -> dict:
    return paired_difference(s, "timely_correct", column, a, b, "episode", cfg.resamples, cfg.seed)


def _ranking(s: pd.DataFrame, keys: list[str]) -> list[str]:
    tcr = s[s["strategy"].isin(keys)].groupby("strategy")["timely_correct"].mean()
    return list(tcr.sort_values(ascending=False).index)


def write(kept: pd.DataFrame, all_runs: pd.DataFrame, turns: pd.DataFrame, episodes: dict[str, Episode],
          cfg: Config, out: Path, delays: tuple[int, int]) -> None:
    low_delay, high_delay = delays
    s0 = kept[kept["added_delay_ms"] == low_delay]
    s2 = kept[kept["added_delay_ms"] == high_delay]
    name = cfg.strategy_name
    fixed = [k for k in cfg.strategies if k not in cfg.adaptive and k in set(s0["strategy"])]
    adaptive = [k for k in cfg.adaptive if k in set(s0["strategy"])]
    deadline = float(s0["deadline_s"].median())
    lines: list[str] = []
    add = lines.append

    add("# Numbers for the paper text\n")
    add(f"Main episodes, models {', '.join(cfg.model_name(m) for m in cfg.models if m in set(kept['model']))}. "
        f"Runs: {len(s0)} at δ = {low_delay / 1000:g} s, {len(s2)} at δ = {high_delay / 1000:g} s "
        f"({len(kept)} in total). Deadline D = {deadline:g} s. All at δ = 0 unless stated.\n")

    # --- IV-B, H1 -------------------------------------------------------------------------------
    add("## H1: adaptive vs fixed (Table II, tab:differences)\n")
    tcr = s0.groupby("strategy")["timely_correct"].mean().sort_values(ascending=False)
    add("Ranking over all models: " + ", ".join(f"{name(k)} {_p(v)}" for k, v in tcr.items()) + ".")
    best_fixed = tcr[fixed].idxmax()  # the same pick as the ranking above when two tie
    for a in adaptive:
        r = _diff(s0, cfg, "strategy", a, best_fixed)
        others = [_diff(s0, cfg, "strategy", a, b) for b in fixed]
        p_holm = holm([o["p"] for o in others])[fixed.index(best_fixed)]
        add(f"- {name(a)}: {_ci(s0[s0['strategy'] == a], cfg)}; vs the best fixed strategy ({name(best_fixed)}, "
            f"{_ci(s0[s0['strategy'] == best_fixed], cfg)}): {_pp(r)}, p_Holm = {p_holm:.3f} (Holm over the "
            f"{len(fixed)} fixed strategies; tab:differences adjusts over all {len(fixed) * len(adaptive)}).")
    if len(adaptive) == 2:
        a, b = adaptive
        r = _diff(s0, cfg, "strategy", b, a)
        add(f"- Stopwatch effect ({name(b)} − {name(a)}): {_pp(r)}.")
        for k in adaptive:
            runs = s0[s0["strategy"] == k]
            add(f"  - {name(k)}: {runs['observe_newer'].mean():.1f} observations and "
                f"{runs['reason_again'].mean():.1f} reasoning steps per run; late (correct after D) "
                f"{_p((runs['class'] == 'late').mean())}; delivered after D (any decision) "
                f"{_p((runs['t_d'] > runs['deadline_s']).mean())}.")
    consts = constant_answers(episodes, deadline)
    add(f"- Constant answers at the trigger (share of the 24 episodes): always proceed {_p(consts['proceed'])}, "
        f"always replan {_p(consts['replan'])}, always escalate {_p(consts['escalate'])}.")
    add("- Best strategy per model: " + "; ".join(
        f"{cfg.model_name(m)} {name(g.groupby('strategy')['timely_correct'].mean().idxmax())} "
        f"{_p(g.groupby('strategy')['timely_correct'].mean().max())}"
        for m, g in s0.groupby("model", sort=False)) + ".")
    add("")

    # --- IV-B, H2 -------------------------------------------------------------------------------
    add("## H2: what each step buys per family (Fig. 3, tab:families)\n")
    fam_tcr = s0.groupby(["family", "strategy"])["timely_correct"].mean().unstack("strategy")
    for fam in sorted(fam_tcr.index):
        f = s0[s0["family"] == fam]
        parts = [f"{name(k)} vs Immediate {_pp(_diff(f, cfg, 'strategy', k, 'immediate'))}"
                 for k in ("heuristic_time", "fixed_reobserve", "reason_only", "fixed_reason_observe")]
        row = fam_tcr.loc[fam]
        add(f"- F{int(fam)} ({cfg.families.get(int(fam), '')}): best {name(row.idxmax())} {_p(row.max())}. "
            + "; ".join(parts) + ".")
    best_per_family = fam_tcr.idxmax(axis=1)
    counts = best_per_family.value_counts()
    add(f"- Families each strategy is best in: " + ", ".join(f"{name(k)} {v}" for k, v in counts.items())
        + f" (no strategy best in more than {counts.max()} of {len(fam_tcr)}).")
    # Each family has the same number of runs per strategy, so the hindsight oracle is the mean of
    # the per-family maxima.
    oracle = fam_tcr.max(axis=1).mean()
    add(f"- Best strategy per family in hindsight: {_p(oracle)}, against {_p(tcr.max())} for the best single "
        f"strategy ({name(tcr.idxmax())}).")
    add("")

    # --- IV-B, failures ---------------------------------------------------------------------------
    add("## Failures (Fig. 4)\n")
    classes = s0["class"].value_counts(normalize=True)
    add("- All runs: " + ", ".join(f"{k} {_p(v)}" for k, v in classes.items()) + ".")
    late = s0[s0["class"] == "late"]
    if len(late):
        share = late["strategy"].value_counts(normalize=True)
        add("- Late runs by strategy (share of all late runs): "
            + ", ".join(f"{name(k)} {_p(v)}" for k, v in share.items()) + ".")
        by_model = late["model"].value_counts(normalize=True)
        add("- Late runs by model: " + ", ".join(f"{cfg.model_name(k)} {_p(v)}" for k, v in by_model.items()) + ".")
    ad = s0[s0["strategy"].isin(adaptive) & s0["delivered"]]
    add(f"- Adaptive runs (both variants, delivered) that concluded without a new observation: "
        f"{_p((ad['observe_newer'] == 0).mean())}"
        + "".join(f"; {name(k)} {_p((g['observe_newer'] == 0).mean())}" for k, g in ad.groupby("strategy")) + ".")
    matched = s0[s0["matched_evidence"]]
    add(f"- Of the proceed/replan decisions that matched the last frame the agent saw, "
        f"{_p(matched['stale'].mean())} no longer applied at delivery (stale; n = {len(matched)}). "
        f"At δ = {high_delay / 1000:g} s: {_p(s2[s2['matched_evidence']]['stale'].mean())}.")
    add(f"- No valid decision, by model: " + ", ".join(
        f"{cfg.model_name(m)} {_p((~g['delivered']).mean())}" for m, g in s0.groupby("model", sort=False)) + ".")
    add("")

    # --- IV-B, P5 ---------------------------------------------------------------------------------
    ep = cfg.timeline_episode
    p5 = s0[s0["episode"] == ep]
    if len(p5) and ep in episodes:
        add(f"## Episode {ep} (Fig. 5)\n")
        timeline = ", ".join(f"{a - episodes[ep].trigger_s:.1f}–{b - episodes[ep].trigger_s:.1f} s {label}"
                             for a, b, label in episodes[ep].timeline if b > episodes[ep].trigger_s)
        add(f"- Ground truth after the trigger: {timeline}.")
        imm = p5[p5["strategy"] == "immediate"]
        add(f"- Immediate: {int((~imm['timely_correct']).sum())} of {len(imm)} runs not timely correct "
            f"(classes: {imm['class'].value_counts().to_dict()}).")
        stale = p5[p5["stale"]]
        add(f"- Stale (saw the open doorway, proceeded after it closed): {len(stale)} runs, median evidence age "
            f"{stale['evidence_age_s'].median():.1f} s; by strategy {stale['strategy'].map(name).value_counts().to_dict()}.")
        good = p5[p5["timely_correct"]]
        add(f"- Timely correct: {len(good)} of {len(p5)} runs; by strategy "
            f"{good['strategy'].map(name).value_counts().to_dict()}; outcomes {good['outcome'].value_counts().to_dict()}.")
        add("")

    # --- IV-B, H3 ---------------------------------------------------------------------------------
    add(f"## H3: latency (Fig. 6, tab:latency), δ = {low_delay / 1000:g} s → {high_delay / 1000:g} s\n")
    for k in [k for k in cfg.strategies if k in set(kept["strategy"])]:
        runs = kept[kept["strategy"] == k]
        r = _diff(runs, cfg, "added_delay_ms", high_delay, low_delay)
        a, b = runs[runs["added_delay_ms"] == low_delay], runs[runs["added_delay_ms"] == high_delay]
        add(f"- {name(k)}: {_p(a['timely_correct'].mean())} → {_p(b['timely_correct'].mean())}, {_pp(r)}; "
            f"steps {a['turns'].mean():.1f} → {b['turns'].mean():.1f}; observations "
            f"{a['observe_newer'].mean():.1f} → {b['observe_newer'].mean():.1f}; late "
            f"{_p((a['class'] == 'late').mean())} → {_p((b['class'] == 'late').mean())}; stale "
            f"{_p(a['stale'].mean())} → {_p(b['stale'].mean())}.")
    add(f"- Ranking at δ = {high_delay / 1000:g} s: " + ", ".join(
        f"{name(k)} {_p(v)}" for k, v in s2.groupby("strategy")["timely_correct"].mean().sort_values(ascending=False).items()) + ".")
    by_model = kept.groupby(["model", "added_delay_ms"])["timely_correct"].mean().unstack()
    add("- Per model: " + "; ".join(f"{cfg.model_name(m)} {_p(r[low_delay])} → {_p(r[high_delay])}"
                                    for m, r in by_model.iterrows()) + ".")
    add("")

    add("## Capability vs speed without added delay\n")
    steps = turns.merge(s0[["run_id", "model"]], on="run_id")
    step_s = steps.groupby("model")["generation_ms"].agg(["mean", "median"]) / 1000
    for m, g in s0.groupby("model", sort=False):
        t = g.groupby("strategy")["timely_correct"].mean()
        reob = g[g["strategy"] == "fixed_reobserve"]
        add(f"- {cfg.model_name(m)}: step {step_s.loc[m, 'mean']:.1f} s mean / {step_s.loc[m, 'median']:.1f} s median; "
            f"Immediate {_p(t.get('immediate'))}, Re-observe twice {_p(t.get('fixed_reobserve'))} "
            f"(late {_p((reob['class'] == 'late').mean())}, any decision after D {_p((reob['t_d'] > reob['deadline_s']).mean())}), "
            f"correct regardless of time {_p(g['correct'].mean())}.")
    add("")

    # --- IV-B, robustness -------------------------------------------------------------------------
    add("## Robustness\n")
    base = s0[s0["strategy"].isin(fixed)]
    add(f"- Order of the fixed strategies at D = {deadline:g} s: " + " > ".join(name(k) for k in _ranking(base, fixed)) + ".")
    raw = all_runs[all_runs["run_id"].isin(s0["run_id"])]
    for d in SHORTER_DEADLINES_S:
        rescored = score(raw, episodes, deadline_s=d)
        rescored = rescored[rescored["main"]]
        order = _ranking(rescored, fixed)
        t = rescored.groupby("strategy")["timely_correct"].mean()
        add(f"- D = {d:g} s: " + " > ".join(f"{name(k)} {_p(t[k])}" for k in order)
            + f"; adaptive {', '.join(f'{name(k)} {_p(t[k])}' for k in adaptive)}.")
    cells = kept.assign(tc=kept["timely_correct"].astype(float)).groupby(
        ["added_delay_ms", "model", "strategy", "episode"])["tc"]
    agree = cells.agg(lambda x: x.nunique() == 1)
    add(f"- Cells (model × strategy × episode × delay) in which all repeats agreed on timely correct: "
        f"{_p(agree.mean())} of {len(agree)}.")
    # How much of the run-level variance lies between cells (episode, model, strategy) rather than
    # between repeats of one cell.
    v_total = kept["timely_correct"].astype(float).var()  # noqa: same column as `tc`
    v_within = cells.var().mean()
    add(f"- Share of variance between repeats of the same cell: {_p(v_within / v_total)} (the rest is between "
        f"episodes, models and strategies).")
    add("")

    (out / "numbers.md").write_text("\n".join(lines) + "\n")

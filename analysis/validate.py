"""The validation report (results/validation.md): what was read and everything that would make a result untrustworthy. Read it before reading any result."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import Config
from .ground_truth import Episode

CAPS = {"decision_limit_exhausted", "tool_limit_exhausted", "observation_limit_exhausted"}


def _table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_none_\n"
    frame = frame.reset_index()
    head = "| " + " | ".join(map(str, frame.columns)) + " |"
    rule = "|" + "---|" * len(frame.columns)
    rows = ["| " + " | ".join(map(str, row)) + " |" for row in frame.to_numpy()]
    return "\n".join([head, rule, *rows]) + "\n"


def report(runs: pd.DataFrame, scored: pd.DataFrame, episodes: dict[str, Episode], cfg: Config, out: Path) -> list[str]:
    """Writes the report and returns the problems that should stop a reader trusting results."""
    problems: list[str] = []
    lines = [f"# Validation\n\nRuns read: {len(runs)}.\n"]

    unmatched = runs[~runs["episode"].isin(episodes)]
    lines.append("## Runs whose episode is not in the dataset\n")
    lines.append(_table(unmatched.groupby("episode", dropna=False).size().rename("runs").to_frame()))
    if len(unmatched):
        problems.append(f"{len(unmatched)} runs have no ground truth")

    kept = scored
    main = kept[kept["main"]]
    lines.append("## Runs per strategy and model (main episodes)\n")
    counts = main.pivot_table(index="strategy", columns="model", values="run_id", aggfunc="count", fill_value=0)
    lines.append(_table(counts))
    expected = sum(1 for e in episodes.values() if e.main)
    short = [(k, m, int(n)) for k in counts.index for m, n in counts.loc[k].items() if n < expected]
    if short:
        lines.append(f"Cells with fewer than {expected} runs (one per main episode): "
                     + ", ".join(f"{k}/{m} ({n})" for k, m, n in short) + "\n")
        problems.append(f"{len(short)} strategy x model cells are incomplete")

    checks = {
        f"context size not {cfg.context_size}": kept["context_size"] != cfg.context_size,
        "conversation trimmed to fit": kept["context_trimmed"] > 0,
        "ended on a step or tool cap": kept["terminal_reason"].isin(CAPS),
        "delivered after its deadline": kept["delivered"] & ~kept["timely"],
        "negative evidence age": kept["evidence_age_s"] < 0,
    }
    lines.append("## Checks (kept runs)\n")
    for name, mask in checks.items():
        n = int(mask.sum())
        lines.append(f"- {name}: {n}")
        if n and name.split()[0] in {"context", "conversation", "negative"}:
            problems.append(f"{n} runs: {name}")
    lines.append("")

    lines.append("## Context size per model\n")
    lines.append(_table(runs.groupby("model")["context_size"].agg(lambda c: ", ".join(map(str, sorted(set(c))))).to_frame()))

    lines.append("## Runs without a decision, by model and how they ended\n")
    lines.append(_table(kept[~kept["delivered"]].groupby(["model", "status", "terminal_reason"]).size().rename("runs").to_frame()))

    lines.append("## Rejected or failed generations\n")
    lines.append(_table(kept.groupby("model")[["rejected", "failed"]].sum()))

    lines.append("## Fixed sequences followed\n")
    expected_turns = {"immediate": (0, 0), "reason_only": (None, 0), "heuristic_time": (0, 1),
                      "fixed_reobserve": (0, 2), "fixed_reason_observe": (1, 1)}
    rows = []
    for key, (reason, observe) in expected_turns.items():
        runs_k = kept[kept["strategy"] == key]
        if runs_k.empty:
            continue
        off = runs_k["observe_newer"] != observe
        if reason is not None:
            off |= runs_k["reason_again"] != reason
        rows.append({"strategy": key, "runs": len(runs_k), "deviating": int((off & runs_k["delivered"]).sum())})
    lines.append(_table(pd.DataFrame(rows).set_index("strategy") if rows else pd.DataFrame()))

    lines.append("## Problems\n")
    lines.extend([f"- {p}" for p in problems] or ["None."])
    out.mkdir(parents=True, exist_ok=True)
    (out / "validation.md").write_text("\n".join(lines) + "\n")
    return problems

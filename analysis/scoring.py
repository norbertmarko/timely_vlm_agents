"""Scoring rules.

For a run of episode e with trigger at recording time r0, deadline D, delivery t_d seconds after
the trigger and r_d in recording time:

- delivered: the run delivered an outcome. Runs without one fail every rate; never drop them.
- timely: delivered and t_d <= D.
- resolvable: some r in [r0, r0 + D) is labelled PROCEED or REPLAN.
- correct (at delivery): PROCEED/REPLAN equals the label at r_d; OPERATOR is correct when the
  episode is not resolvable. A delivery past the end of the clip has no label and is not correct.
- timely_correct: timely and correct. TCR is its mean.
- stale: PROCEED/REPLAN that matched the label at the newest evidence the agent saw, but not at
  delivery (the scene changed while it decided).
- matched_evidence: PROCEED/REPLAN that matched the label at the newest evidence the agent saw,
  whether or not it still applied at delivery (stale runs are the ones where it no longer did).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .ground_truth import DECIDABLE, Episode

OPERATOR = "OPERATOR"

# Mutually exclusive outcome classes, in the order the failure figure stacks them.
CLASSES = [
    "timely_correct",
    "late",
    "wrong",
    "unsupported",
    "unnecessary_escalation",
    "no_decision",
]


def score_run(run: dict, episode: Episode, deadline_s: float) -> dict:
    outcome = run.get("outcome")
    delivered = run.get("status") == "completed" and isinstance(outcome, str)
    resolvable = episode.resolvable(deadline_s)
    result = {
        "delivered": delivered,
        "resolvable": resolvable,
        "t_d": np.nan,
        "r_d": np.nan,
        "label_at_delivery": None,
        "timely": False,
        "correct": False,
        "timely_correct": False,
        "stale": False,
        "matched_evidence": False,
        "evidence_age_s": np.nan,
        "premature_escalation": False,
        "class": "no_decision",
    }
    if not delivered or pd.isna(run.get("decision_ns")) or pd.isna(run.get("trigger_ns")):
        return result

    decision_ns, trigger_ns = int(run["decision_ns"]), int(run["trigger_ns"])
    t_d = (decision_ns - trigger_ns) / 1e9
    r_d = (decision_ns - episode.recording_start_ns) / 1e9
    label = episode.label_at(r_d)
    timely = t_d <= deadline_s
    if outcome in DECIDABLE:
        correct = label == outcome
    elif outcome == OPERATOR:
        correct = not resolvable
    else:
        correct = False

    stale = matched_evidence = False
    newest = run.get("newest_evidence_ns")
    if not pd.isna(newest):
        r_e = (int(newest) - episode.recording_start_ns) / 1e9
        result["evidence_age_s"] = (decision_ns - int(newest)) / 1e9
        matched_evidence = outcome in DECIDABLE and episode.label_at(r_e) == outcome
        stale = matched_evidence and not correct

    if timely and correct:
        kind = "timely_correct"
    elif correct:
        kind = "late"
    elif outcome == OPERATOR:
        kind = "unnecessary_escalation"
    elif label == "UNRESOLVED":
        kind = "unsupported"
    else:
        kind = "wrong"

    result.update(
        t_d=t_d,
        r_d=r_d,
        label_at_delivery=label,
        timely=timely,
        correct=correct,
        timely_correct=timely and correct,
        stale=stale,
        matched_evidence=matched_evidence,
        premature_escalation=outcome == OPERATOR and int(run.get("observe_newer") or 0) == 0,
        **{"class": kind},
    )
    return result


def constant_answers(episodes: dict[str, Episode], deadline_s: float) -> dict[str, float]:
    """Share of main episodes in which a constant answer given at the trigger, without a model, is
    correct: proceed or replan when the scene supports it at the trigger, escalate when the
    episode is not resolvable within the deadline."""
    main = [e for e in episodes.values() if e.main]
    if not main:
        return {}
    at_trigger = [e.label_at(e.trigger_s) for e in main]
    return {
        "proceed": float(np.mean([label == "PROCEED_CURRENT_ROUTE" for label in at_trigger])),
        "replan": float(np.mean([label == "REPLAN_ROUTE" for label in at_trigger])),
        "escalate": float(np.mean([not e.resolvable(deadline_s) for e in main])),
    }


def score(runs: pd.DataFrame, episodes: dict[str, Episode], deadline_s: float | None = None) -> pd.DataFrame:
    """Scores every run whose episode is known, at its own deadline unless one is given."""
    rows = []
    for run in runs.to_dict("records"):
        episode = episodes.get(run["episode"])
        if episode is None:
            continue
        deadline = deadline_s if deadline_s is not None else (run["deadline_ms"] or 0) / 1000
        rows.append({**run, "deadline_s": deadline, "family": episode.family,
                     "main": episode.main, **score_run(run, episode, deadline)})
    return pd.DataFrame(rows)

"""Read the run files under results/runs into two tables: one row per run, one row per finished step.

Times in the files are seconds after the trigger; here they are nanoseconds of recording time again,
kept as integers end to end.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .config import ROOT

RUNS = ROOT / "results" / "runs"
NS_COLUMNS = {"trigger_ns", "decision_ns", "newest_evidence_ns", "start_ns", "end_ns", "elapsed_ns"}


def _ns(seconds: float | None, origin: int = 0) -> int | None:
    return None if seconds is None else origin + round(seconds * 1e9)


def run_row(doc: dict) -> dict:
    trigger = int(doc["trigger_ns"])
    decision = doc["decision"] or {}
    done = [s for s in doc["steps"] if s["status"] == "completed"]
    return {
        "run_id": doc["run_id"],
        "strategy": doc["strategy"],
        "model": doc["model"],
        "context_size": doc["context_size"],
        "episode": doc["episode"],
        "status": doc["status"],
        "terminal_reason": doc["terminal_reason"],
        "outcome": decision.get("outcome"),
        "started_at": doc["started_at"],
        "completed_at": doc["completed_at"],
        "trigger_ns": trigger,
        "decision_ns": _ns(decision.get("delivered_s"), trigger),
        "newest_evidence_ns": _ns(decision.get("newest_frame_s"), trigger),
        "added_delay_ms": round(doc["added_delay_s"] * 1000),
        "deadline_ms": round(doc["deadline_s"] * 1000),
        "turns": len(done),
        "reason_again": sum(s["action"] == "reason" for s in done),
        "observe_newer": sum(s["action"] == "observe" for s in done),
        "rejected": sum(s["status"] == "rejected" for s in doc["steps"]),
        "failed": sum(s["status"] == "failed" for s in doc["steps"]),
        "context_trimmed": doc.get("notes", []).count("context trimmed"),
        "input_tokens": sum(s["input_tokens"] or 0 for s in done),
        "output_tokens": sum(s["output_tokens"] or 0 for s in done),
        "generation_ms": sum(s["generation_s"] for s in done) * 1000,
    }


def step_rows(doc: dict) -> list[dict]:
    trigger = int(doc["trigger_ns"])
    actions = {"reason": "REASON_AGAIN", "observe": "OBSERVE_NEWER", "conclude": "CONCLUDE"}
    return [{
        "run_id": doc["run_id"],
        "turn": index,
        "meta_action": actions.get(s["action"], s["action"]),
        "terminal_outcome": s["outcome"],
        "start_ns": _ns(s["start_s"], trigger),
        "end_ns": _ns(s["end_s"], trigger),
        "generation_ms": s["generation_s"] * 1000,
        "input_tokens": s["input_tokens"],
        "output_tokens": s["output_tokens"],
        "newest_evidence_ns": _ns(s["newest_frame_s"], trigger),
        "elapsed_ns": _ns(s["elapsed_s"]),
        "step_fits": s["another_step_fits"],
        "planned_action": s["planned_action"],
    } for index, s in enumerate(s for s in doc["steps"] if s["status"] == "completed")]


def load_runs(folder: Path = RUNS) -> tuple[pd.DataFrame, pd.DataFrame]:
    docs = [json.loads(path.read_text()) for path in folder.rglob("*.json")]
    docs.sort(key=lambda d: (d["started_at"], d["run_id"]))
    runs = pd.DataFrame([run_row(d) for d in docs])
    turns = pd.DataFrame([row for d in docs for row in step_rows(d)])
    for frame in (runs, turns):
        for column in NS_COLUMNS & set(frame.columns):
            frame[column] = frame[column].astype("Int64")
    return runs, turns

from analysis.load_runs import load_runs, run_row
from analysis.config import load_config


def doc(**changes):
    step = {"status": "completed", "action": "observe", "input_tokens": 10, "output_tokens": 2, "generation_s": 0.5}
    return {"run_id": "1", "strategy": "adaptive", "model": "m", "context_size": 1, "episode": "P5", "status": "completed",
            "terminal_reason": "outcome_submitted", "started_at": "", "completed_at": "", "trigger_ns": "1795790473686857002",
            "added_delay_s": 2.0, "deadline_s": 18.0, "steps": [step, {**step, "status": "rejected"}],
            "decision": {"outcome": "REPLAN_ROUTE", "delivered_s": 14.123456789, "newest_frame_s": -0.022875442}} | changes


def test_times_are_exact_nanoseconds_again():
    row = run_row(doc())
    assert row["decision_ns"] == 1795790473686857002 + 14_123_456_789
    assert row["newest_evidence_ns"] == 1795790473686857002 - 22_875_442


def test_only_finished_steps_count():
    row = run_row(doc())
    assert (row["turns"], row["rejected"], row["input_tokens"]) == (1, 1, 10)


def test_a_run_without_a_decision_has_no_outcome():
    assert run_row(doc(decision=None))["outcome"] is None


def test_every_run_of_the_paper_is_there():
    runs, _ = load_runs()
    cfg = load_config()
    cells = runs.groupby(["added_delay_ms", "model", "strategy", "episode"]).size()
    assert len(runs) == 8400 and len(cells) == 2 * 5 * len(cfg.strategies) * 24 and set(cells) == {5}

from analysis.ground_truth import Episode
from analysis.scoring import constant_answers, score_run
from analysis.stats import holm, wilson

START = 1_000_000_000_000
P5 = Episode(
    id="P5", family=3, recording_start_ns=START, trigger_s=1.0, main=True,
    timeline=((0.0, 6.8, "UNRESOLVED"), (6.8, 10.7, "PROCEED_CURRENT_ROUTE"),
              (10.7, 13.5, "UNRESOLVED"), (13.5, 20.0, "REPLAN_ROUTE")),
)
P6 = Episode(id="P6", family=4, recording_start_ns=START, trigger_s=1.0, main=True,
             timeline=((0.0, 20.0, "UNRESOLVED"),))


def run(outcome, at_s, evidence_s=None, status="completed", observe=1):
    return {
        "status": status, "outcome": outcome, "observe_newer": observe,
        "trigger_ns": START + 1_000_000_000,
        "decision_ns": START + int(at_s * 1e9),
        "newest_evidence_ns": START + int((evidence_s if evidence_s is not None else at_s) * 1e9),
    }


def test_proceed_inside_its_window_is_timely_correct():
    r = score_run(run("PROCEED_CURRENT_ROUTE", 8.0), P5, 18)
    assert r["timely_correct"] and r["class"] == "timely_correct"
    assert abs(r["t_d"] - 7.0) < 1e-9


def test_interval_edges_are_half_open():
    assert score_run(run("REPLAN_ROUTE", 13.5), P5, 18)["correct"]
    assert not score_run(run("PROCEED_CURRENT_ROUTE", 10.7), P5, 18)["correct"]


def test_proceed_seen_in_the_window_but_delivered_after_it_is_stale():
    r = score_run(run("PROCEED_CURRENT_ROUTE", 14.0, evidence_s=9.0), P5, 18)
    assert r["stale"] and not r["correct"] and r["class"] == "wrong"
    assert abs(r["evidence_age_s"] - 5.0) < 1e-9


def test_conclusion_while_the_scene_is_unresolved_is_unsupported():
    assert score_run(run("REPLAN_ROUTE", 2.0), P5, 18)["class"] == "unsupported"


def test_correct_after_the_deadline_is_late():
    r = score_run(run("REPLAN_ROUTE", 15.0), P5, 10)
    assert r["correct"] and not r["timely"] and r["class"] == "late"


def test_operator_is_correct_only_when_nothing_becomes_decidable_before_the_deadline():
    assert score_run(run("OPERATOR", 3.0), P6, 18)["timely_correct"]
    assert score_run(run("OPERATOR", 3.0), P5, 18)["class"] == "unnecessary_escalation"
    # P5 becomes decidable 5.8 s after the trigger: a 5 s deadline makes escalating correct.
    assert score_run(run("OPERATOR", 3.0), P5, 5)["correct"]


def test_escalating_without_looking_again_is_premature():
    assert score_run(run("OPERATOR", 3.0, observe=0), P6, 18)["premature_escalation"]


def test_a_run_without_an_outcome_counts_as_a_failure():
    r = score_run(run(None, 3.0, status="failed_safe"), P5, 18)
    assert not r["delivered"] and not r["timely_correct"] and r["class"] == "no_decision"


def test_a_delivery_after_the_clip_ends_has_no_label_and_is_not_correct():
    r = score_run(run("REPLAN_ROUTE", 20.5), P5, 30)
    assert r["label_at_delivery"] is None and not r["correct"]


def test_wilson_interval_and_holm():
    low, high = wilson(5, 10)
    assert 0.23 < low < 0.24 and 0.76 < high < 0.77
    assert holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]


def test_a_decision_matching_the_last_frame_counts_whether_or_not_it_went_stale():
    fresh = score_run(run("PROCEED_CURRENT_ROUTE", 8.0, evidence_s=7.5), P5, 18)
    stale = score_run(run("PROCEED_CURRENT_ROUTE", 14.0, evidence_s=9.0), P5, 18)
    assert fresh["matched_evidence"] and not fresh["stale"]
    assert stale["matched_evidence"] and stale["stale"]


def test_constant_answers_are_judged_at_the_trigger_and_escalation_by_resolvability():
    clear = Episode(id="S1", family=1, recording_start_ns=START, trigger_s=1.0, main=True,
                    timeline=((0.0, 20.0, "PROCEED_CURRENT_ROUTE"),))
    shares = constant_answers({"P5": P5, "P6": P6, "S1": clear}, 18)
    # Proceed is right only in S1 (P5 is unresolved at its trigger); escalation only in P6.
    assert shares == {"proceed": 1 / 3, "replan": 0.0, "escalate": 1 / 3}

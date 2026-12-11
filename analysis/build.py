"""Regenerate every output from the run files: `uv run python -m analysis.build`.

Outputs, all under results/: validation.md, tables/*.tex (+ .csv), figures/*.pdf (+ .png),
numbers.md (the headline numbers, for writing the text).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from . import figures, paper_numbers, style, tables, validate
from .config import ROOT, load_config
from .ground_truth import load_episodes
from .load_runs import load_runs
from .scoring import constant_answers, score

RESULTS = ROOT / "results"

# The two latency conditions: no added delay (main results) and 2 s added to every step (H3).
DELAYS = (0, 2000)


def read_captions(path: Path = ROOT / "captions.md") -> dict[str, str]:
    """`## key` headings in captions.md, each followed by its caption text."""
    captions, key, text = {}, None, []
    for line in path.read_text().splitlines():
        heading = re.match(r"^## (\S+)", line)
        if heading:
            if key:
                captions[key] = " ".join(text).strip()
            key, text = heading.group(1), []
        elif key and line.strip():
            text.append(line.strip())
    if key:
        captions[key] = " ".join(text).strip()
    return captions


def main() -> int:
    cfg = load_config()
    runs, turns = load_runs()
    episodes = load_episodes(ROOT / "episodes.yaml", cfg.main_episode_pattern)
    scored = score(runs, episodes)

    problems = validate.report(runs, scored, episodes, cfg, RESULTS)
    # The main results use the runs without added delay; the latency results compare both delays.
    kept = scored[scored["main"]]
    s = kept[kept["added_delay_ms"] == DELAYS[0]].copy()
    s2 = kept[kept["added_delay_ms"] == DELAYS[1]].copy()
    if s.empty:
        print("No scored runs in the main episodes yet.")
        return 1

    style.apply()
    captions = read_captions()
    tables_out = RESULTS / "tables"
    constants = constant_answers(episodes, float(s["deadline_s"].median()))
    tables.main_tcr(s, cfg, captions, tables_out, turns=turns, constants=constants)
    tables.supporting(s, cfg, captions, tables_out)
    tables.models(s, turns, cfg, captions, tables_out)
    tables.differences(s, cfg, captions, tables_out)
    tables.families(s, cfg, captions, tables_out)
    if not s2.empty:
        tables.main_tcr(s2, cfg, captions, tables_out, turns=turns, name="main_tcr_delay2")
        tables.differences(s2, cfg, captions, tables_out, name="differences_delay2")
        tables.latency(kept, cfg, captions, tables_out, DELAYS)

    out = RESULTS / "figures"
    figures.tcr_by_strategy(s, cfg, out)
    figures.family_heatmap(s, cfg, out)
    figures.correct_by_time(s, cfg, out)
    figures.outcome_breakdown(s, cfg, out)
    figures.model_tradeoff(s, turns, cfg, out)
    figures.tcr_by_delay(kept, cfg, out)
    if cfg.timeline_episode in episodes:
        figures.episode_timeline(s, turns, episodes[cfg.timeline_episode], cfg, out)

    scored.to_csv(RESULTS / "scored_runs.csv", index=False)
    paper_numbers.write(kept, runs, turns, episodes, cfg, RESULTS, DELAYS)
    print(f"{len(runs)} runs read, {len(s)} in the main results.")
    for problem in problems:
        print(f"check: {problem}")
    print(f"Outputs in {RESULTS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

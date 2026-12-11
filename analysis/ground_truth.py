"""Ground truth from gt/: the family and the labelled timeline of each recording.

Timelines are in seconds from the recording start, half-open [from, to). A time past the last
interval (after the clip ends) has no label.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

DECIDABLE = {"PROCEED_CURRENT_ROUTE", "REPLAN_ROUTE"}


@dataclass(frozen=True)
class Episode:
    id: str
    family: int | None
    recording_start_ns: int
    trigger_s: float
    timeline: tuple[tuple[float, float, str], ...]
    main: bool

    def label_at(self, recording_s: float) -> str | None:
        for start, end, label in self.timeline:
            if start <= recording_s < end:
                return label
        return None

    def resolvable(self, deadline_s: float) -> bool:
        """Some time in [trigger, trigger + deadline) has a PROCEED or REPLAN label."""
        start, end = self.trigger_s, self.trigger_s + deadline_s
        return any(
            label in DECIDABLE and a < end and b > start for a, b, label in self.timeline
        )


def load_episodes(folder: Path, main_pattern: str) -> dict[str, Episode]:
    pattern = re.compile(main_pattern)
    files = [yaml.safe_load(path.read_text()) for path in sorted(folder.glob("*.yaml"))]
    return {
        data["id"]: Episode(
            id=data["id"],
            family=data["family"],
            recording_start_ns=int(data["recording_start_ns"]),
            trigger_s=float(data["trigger_s"]),
            timeline=tuple((float(i["from_s"]), float(i["to_s"]), i["label"]) for i in data["timeline"]),
            main=bool(pattern.match(data["id"])),
        )
        for data in files
    }

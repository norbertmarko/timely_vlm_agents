"""The analysis configuration (config.yaml at the repository root)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Config:
    context_size: int
    strategies: dict[str, str]
    adaptive: list[str]
    models: dict[str, str]
    families: dict[int, str]
    main_episode_pattern: str
    timeline_episode: str
    resamples: int
    seed: int

    def strategy_name(self, key: str) -> str:
        return self.strategies.get(key, key)

    def model_name(self, key: str) -> str:
        return self.models.get(key, key)


def load_config(path: Path = ROOT / "config.yaml") -> Config:
    raw = yaml.safe_load(path.read_text())
    return Config(
        context_size=int(raw["context_size"]),
        strategies=dict(raw["strategies"]),
        adaptive=list(raw["adaptive"]),
        models=dict(raw["models"]),
        families={int(k): v for k, v in raw["families"].items()},
        main_episode_pattern=raw["main_episode_pattern"],
        timeline_episode=raw["timeline_episode"],
        resamples=int(raw["bootstrap"]["resamples"]),
        seed=int(raw["bootstrap"]["seed"]),
    )

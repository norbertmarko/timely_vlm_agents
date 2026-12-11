"""Figure definitions. Each function takes scored runs (main episodes, included models) and writes
one PDF for the paper and one PNG for a quick look. Text stays minimal: what a figure shows goes
in its caption (captions.md)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from . import style
from .config import Config
from .ground_truth import Episode
from .stats import cluster_bootstrap_mean

MODEL_MARKERS = ["o", "s", "D", "^", "v", "P", "X"]

CLASS_NAMES = {
    "timely_correct": "Timely correct",
    "late": "Correct, late",
    "wrong": "Wrong",
    "unsupported": "Unsupported",
    "unnecessary_escalation": "Needless escalation",
    "no_decision": "No decision",
}


def _save(fig: plt.Figure, out: Path, name: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf")
    fig.savefig(out / f"{name}.png")
    plt.close(fig)


def _legend_below(ax, gap: float = 3.8, **kwargs) -> None:
    """A legend under the x-axis label, a fixed distance below the axes whatever their height."""
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0), borderaxespad=gap, **kwargs)


def _present(order: list[str], values) -> list[str]:
    values = set(values)
    return [key for key in order if key in values]


def tcr_by_strategy(s: pd.DataFrame, cfg: Config, out: Path) -> None:
    """Pooled TCR per strategy with an episode-bootstrap CI; each model's TCR as a small marker."""
    strategies = _present(list(cfg.strategies), s["strategy"])
    models = _present(list(cfg.models), s["model"])
    colors = style.strategy_colors(list(cfg.strategies))
    fig, ax = plt.subplots(figsize=(style.COLUMN_IN, 0.28 * len(strategies) + 0.75))
    y = np.arange(len(strategies))[::-1]
    offsets = np.linspace(-0.22, 0.22, len(models)) if len(models) > 1 else [0.0]
    for row, key in zip(y, strategies):
        runs = s[s["strategy"] == key]
        for offset, model, marker in zip(offsets, models, MODEL_MARKERS):
            cell = runs[runs["model"] == model]
            if len(cell):
                ax.scatter(cell["timely_correct"].mean(), row + offset, marker=marker, s=9,
                           facecolor="white", edgecolor=style.INK_2, linewidth=0.6, zorder=3.5)
        low, high = cluster_bootstrap_mean(runs, "timely_correct", "episode", cfg.resamples, cfg.seed)
        ax.plot([low, high], [row, row], color=colors[key], linewidth=2, solid_capstyle="round", zorder=3)
        ax.scatter(runs["timely_correct"].mean(), row, s=34, color=colors[key],
                   edgecolor="white", linewidth=1.2, zorder=4)
    ax.set_yticks(y, [cfg.strategy_name(k) for k in strategies])
    ax.set_xlim(-0.02, 1)  # room for a model marker at 0
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100"])
    ax.set_xlabel("Timely correct rate (%)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    handles = [Line2D([], [], marker=m, linestyle="", markersize=3.5, markerfacecolor="white",
                      markeredgecolor=style.INK_2, markeredgewidth=0.6, label=cfg.model_name(k))
               for k, m in zip(models, MODEL_MARKERS)]
    _legend_below(ax, handles=handles, ncol=2 if len(handles) == 4 else 3, handletextpad=0.2,
                  columnspacing=0.9)
    _save(fig, out, "tcr_by_strategy")


def family_heatmap(s: pd.DataFrame, cfg: Config, out: Path) -> None:
    strategies = _present(list(cfg.strategies), s["strategy"])
    families = sorted(f for f in s["family"].dropna().unique())
    table = s.groupby(["strategy", "family"])["timely_correct"].mean().unstack("family")
    table = table.reindex(index=strategies, columns=families)
    fig, ax = plt.subplots(figsize=(style.COLUMN_IN - 0.05, 0.225 * len(strategies) + 0.55))
    cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list("blues", style.BLUES)
    ax.imshow(table.to_numpy(float), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            value = table.iat[i, j]
            if np.isnan(value):
                continue
            ax.text(j, i, f"{100 * value:.0f}", ha="center", va="center", fontsize=9,
                    color="white" if value >= 0.55 else style.INK)
    ax.set_yticks(range(len(strategies)), [cfg.strategy_name(k) for k in strategies])
    short = {1: "F1\nSufficient", 2: "F2\nHard to read", 3: "F3\nLater", 4: "F4\nUnresolved"}
    ax.set_xticks(range(len(families)), [short.get(int(f), str(f)) for f in families])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks(np.arange(-0.5, len(families)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(strategies)), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", length=0)
    _save(fig, out, "family_heatmap")


def correct_by_time(s: pd.DataFrame, cfg: Config, out: Path) -> None:
    """Share of runs with a correct decision delivered by t seconds after the trigger."""
    strategies = _present(list(cfg.strategies), s["strategy"])
    colors = style.strategy_colors(list(cfg.strategies))
    horizon = float(s["deadline_s"].max())
    grid = np.linspace(0, horizon, 400)
    fig, ax = plt.subplots(figsize=(style.COLUMN_IN, 2.1))
    for key in strategies:
        runs = s[s["strategy"] == key]
        times = np.sort(runs.loc[runs["correct"], "t_d"].to_numpy(float))
        share = np.searchsorted(times, grid, side="right") / len(runs)
        ax.plot(grid, share, color=colors[key], label=cfg.strategy_name(key), drawstyle="steps-post")
    ax.set_xlim(0, horizon)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100"])
    ax.set_xlabel("Time since trigger (s)")
    ax.set_ylabel("Correct and delivered (%)")
    _legend_below(ax, ncol=3, handlelength=1.2, columnspacing=0.9)
    _save(fig, out, "correct_by_time")


def outcome_breakdown(s: pd.DataFrame, cfg: Config, out: Path) -> None:
    strategies = _present(list(cfg.strategies), s["strategy"])
    classes = list(CLASS_NAMES)
    # Correct in the sequential blue; failures on the orange ramp, darker the further from
    # correct; no decision at all in neutral grey.
    colors = [style.BLUES[5], *style.ORANGES[1:], style.NEUTRAL]
    shares = s.groupby("strategy")["class"].value_counts(normalize=True).unstack().reindex(
        index=strategies, columns=classes).fillna(0)
    fig, ax = plt.subplots(figsize=(style.COLUMN_IN - 0.1, 0.21 * len(strategies) + 0.55))
    y = np.arange(len(strategies))[::-1]
    left = np.zeros(len(strategies))
    for kind, color in zip(classes, colors):
        values = shares[kind].to_numpy()
        ax.barh(y, values, left=left, height=0.74, color=color, edgecolor="white", linewidth=0.8,
                label=CLASS_NAMES[kind])
        left += values
    ax.set_yticks(y, [cfg.strategy_name(k) for k in strategies])
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100"])
    ax.set_xlabel("Runs (%)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="upper center", bbox_to_anchor=(0.28, 0), borderaxespad=3.4, ncol=3, handlelength=0.9,
              handletextpad=0.4, columnspacing=0.8, borderpad=0, labelspacing=0.3)
    _save(fig, out, "outcome_breakdown")


def episode_timeline(s: pd.DataFrame, turns: pd.DataFrame, episode: Episode, cfg: Config, out: Path) -> None:
    """Every run of one episode: its actions over scene time, on the ground-truth intervals."""
    runs = s[s["episode"] == episode.id]
    if runs.empty:
        return
    strategies = _present(list(cfg.strategies), runs["strategy"])
    models = _present(list(cfg.models), runs["model"])
    # One lane per model, five runs on top of each other; a gap sets the strategies apart. Steps
    # are grey, so that colour is left for what matters: whether the decision was right.
    gap = 1.0
    group = len(models) + gap
    height = group * len(strategies) - gap
    fig, ax = plt.subplots(figsize=(3.3, 0.063 * height + 0.45))
    shade = {"PROCEED_CURRENT_ROUTE": style.BLUES[0], "REPLAN_ROUTE": style.ORANGES[0]}
    names = {"PROCEED_CURRENT_ROUTE": "Proceed", "REPLAN_ROUTE": "Replan"}
    horizon = float(runs["deadline_s"].max())
    for start, end, label in episode.timeline:
        a, b = max(start - episode.trigger_s, 0), min(end - episode.trigger_s, horizon)
        if label in shade and b > a:
            ax.axvspan(a, b, color=shade[label], linewidth=0, zorder=0)
            ax.text((a + b) / 2, 1.01, names[label], transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=8.5, color=style.INK)
    by_run = turns.groupby("run_id")
    late_x = horizon + 0.6  # decisions after the deadline, gathered in a strip past the axis
    centres = []
    for g, key in enumerate(strategies):
        top = height - g * group
        centres.append(top - (len(models) - 1) / 2)
        if g:
            ax.axhline(top + (gap + 1) / 2, color=style.INK_2, linewidth=0.5, zorder=1)
        for m, model in enumerate(models):
            y = top - m
            for run in runs[(runs["strategy"] == key) & (runs["model"] == model)].itertuples():
                trigger = int(run.trigger_ns)
                last = 0.0
                if run.run_id in by_run.groups:
                    for turn in by_run.get_group(run.run_id).itertuples():
                        if pd.isna(turn.end_ns) or turn.meta_action == "CONCLUDE":
                            continue
                        t = (int(turn.end_ns) - trigger) / 1e9
                        last = max(last, t)
                        if turn.meta_action == "OBSERVE_NEWER":
                            ax.scatter(t, y, marker="o", s=6.5, facecolor="white", edgecolor=style.INK_2,
                                       linewidth=0.55, zorder=3)
                        else:
                            ax.scatter(t, y, marker="|", s=13, color=style.INK, linewidth=0.7, zorder=3.2)
                delivered = not np.isnan(run.t_d)
                end = run.t_d if delivered else last
                ax.plot([0, min(end, horizon)], [y, y], color="#d4d4d4", linewidth=0.6, zorder=2)
                if delivered and run.t_d > horizon:
                    ax.scatter(late_x, y, marker=">", s=13, color=style.WRONG, linewidth=0,
                               clip_on=False, zorder=4)
                elif delivered and run.correct:
                    ax.scatter(run.t_d, y, marker="o", s=19, facecolor=style.CORRECT, edgecolor="white",
                               linewidth=0.5, clip_on=False, zorder=5)
                elif delivered:
                    ax.scatter(run.t_d, y, marker="x", s=13, color=style.WRONG, linewidth=1.0, zorder=4)
    wrapped = {"Reason only": "Reason\nonly", "Observe once": "Observe\nonce", "Re-observe twice": "Re-observe\ntwice",
               "Reason, then observe": "Reason, then\nobserve", "Adaptive + stopwatch": "Adaptive +\nstopwatch"}
    labels = [cfg.strategy_name(k) for k in strategies]
    ax.set_yticks(centres, [wrapped.get(n, n) for n in labels], linespacing=0.95)
    ax.set_ylim(0, height + 1)
    ax.set_xlim(0, horizon + 1.1)
    ax.spines["bottom"].set_bounds(0, horizon)
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18])
    ax.set_xlabel("Time since trigger (s)", labelpad=2)
    ax.grid(False)
    ax.tick_params(axis="y", length=0)
    ax.axvline(horizon, color=style.INK, linewidth=0.9, linestyle=(0, (3, 2)), zorder=1)
    handles = [
        Line2D([], [], marker="|", linestyle="", color=style.INK, markersize=5, label="Reason"),
        Line2D([], [], marker="o", linestyle="", markerfacecolor="white", markeredgecolor=style.INK_2,
               markersize=3.4, label="Observe"),
        Line2D([], [], marker="o", linestyle="", color=style.CORRECT, markeredgecolor="white",
               markeredgewidth=0.5, markersize=5.2, label="Correct"),
        Line2D([], [], marker="x", linestyle="", color=style.WRONG, markersize=4.2, label="Wrong"),
        Line2D([], [], marker=">", linestyle="", color=style.WRONG, markeredgewidth=0, markersize=4.4, label="Late"),
    ]
    # Centred under the whole figure, labels included, to fit on one line.
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.40, 0), borderaxespad=3.3, ncol=5,
              handletextpad=0.0, columnspacing=0.6, borderpad=0)
    _save(fig, out, f"timeline_{episode.id}")


def model_tradeoff(s: pd.DataFrame, turns: pd.DataFrame, cfg: Config, out: Path) -> None:
    """Per model: median generation time per step against TCR over all strategies."""
    models = _present(list(cfg.models), s["model"])
    steps = turns.merge(s[["run_id", "model"]], on="run_id")
    fig, ax = plt.subplots(figsize=(style.COLUMN_IN, 1.9))
    for model in models:
        runs = s[s["model"] == model]
        x = steps.loc[steps["model"] == model, "generation_ms"].median() / 1000
        tcr = runs["timely_correct"].mean()
        low, high = cluster_bootstrap_mean(runs, "timely_correct", "episode", cfg.resamples, cfg.seed)
        ax.plot([x, x], [low, high], color=style.NEUTRAL, linewidth=1.5, solid_capstyle="round", zorder=2)
        ax.scatter(x, tcr, s=22, color=style.CATEGORICAL[0], edgecolor="white", linewidth=1, zorder=3)
        ax.annotate(cfg.model_name(model), (x, tcr), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=7, color=style.INK)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(plt.matplotlib.ticker.FormatStrFormatter("%g"))
    ax.xaxis.set_major_locator(plt.matplotlib.ticker.FixedLocator([0.1, 0.25, 0.5, 1, 2, 4, 8, 16]))
    ax.xaxis.set_minor_formatter(plt.matplotlib.ticker.NullFormatter())
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100"])
    ax.set_xlabel("Median step time (s)")
    ax.set_ylabel("Timely correct rate (%)")
    _save(fig, out, "model_tradeoff")


def tcr_by_delay(s: pd.DataFrame, cfg: Config, out: Path) -> None:
    """The H3 slope chart: TCR per strategy at each added delay, pooled over models, with
    episode-bootstrap 95% CIs. Drawn only once runs with more than one added delay exist."""
    delays = sorted(s["added_delay_ms"].unique())
    if len(delays) < 2:
        return
    strategies = _present(list(cfg.strategies), s["strategy"])
    colors = style.strategy_colors(list(cfg.strategies))
    fig, ax = plt.subplots(figsize=(style.COLUMN_IN, 2.3))
    x = np.arange(len(delays), dtype=float)
    # Spread the strategies a little sideways so their intervals do not hide each other.
    offsets = np.linspace(-0.12, 0.12, len(strategies))
    for key, offset in zip(strategies, offsets):
        runs = s[s["strategy"] == key]
        means, lows, highs = [], [], []
        for delay in delays:
            cell = runs[runs["added_delay_ms"] == delay]
            low, high = cluster_bootstrap_mean(cell, "timely_correct", "episode", cfg.resamples, cfg.seed)
            means.append(cell["timely_correct"].mean())
            lows.append(low)
            highs.append(high)
        xs = x + offset
        ax.vlines(xs, lows, highs, color=colors[key], linewidth=1.0, alpha=0.55, zorder=2)
        ax.plot(xs, means, color=colors[key], marker="o", markersize=3.5, markeredgecolor="white",
                markeredgewidth=0.6, label=cfg.strategy_name(key), zorder=3)
    ax.set_xticks(x, [f"{d / 1000:g} s" for d in delays])
    ax.set_xlim(-0.45, len(delays) - 0.55)
    ax.set_ylim(0, 0.75)
    ax.set_yticks([0, 0.25, 0.5, 0.75], ["0", "25", "50", "75"])
    ax.set_xlabel("Added delay per step")
    ax.set_ylabel("Timely correct rate (%)")
    ax.grid(axis="x", visible=False)
    _legend_below(ax, ncol=3, handlelength=1.2, columnspacing=0.9)
    _save(fig, out, "tcr_by_delay")

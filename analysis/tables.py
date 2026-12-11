"""LaTeX table definitions (booktabs; add \\usepackage{booktabs} to the paper). Each table is a
complete float with its caption from captions.md, ready to \\input or paste. A CSV of the same
numbers is written beside it."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .stats import cluster_bootstrap_mean, holm, paired_difference


def _pct(value: float, digits: int = 0) -> str:
    return "--" if pd.isna(value) else f"{100 * value:.{digits}f}"


def _signed(value: float) -> str:
    """Percentage points with a sign; a typographic minus, not a hyphen."""
    return f"{100 * value:+.0f}".replace("-", "$-$")


def _ci(low: float, high: float) -> str:
    return "" if pd.isna(low) else f"\\,{{\\scriptsize[{100 * low:.0f}, {100 * high:.0f}]}}"


def _stack(name: str) -> str:
    """A column heading on two lines (all but the last word, then the last word)."""
    words = name.split()
    if len(words) < 2:
        return name
    return f"\\begin{{tabular}}[b]{{@{{}}c@{{}}}}{' '.join(words[:-1])}\\\\{words[-1]}\\end{{tabular}}"


def _float(label: str, body: str, caption: str, wide: bool) -> str:
    env = "table*" if wide else "table"
    return (
        f"\\begin{{{env}}}[t]\n\\centering\n\\caption{{{caption}}}\n\\label{{{label}}}\n"
        f"{body}\\end{{{env}}}\n"
    )


def _write(out: Path, name: str, tex: str, frame: pd.DataFrame) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.tex").write_text(tex)
    frame.to_csv(out / f"{name}.csv")


def main_tcr(s: pd.DataFrame, cfg: Config, captions: dict, out: Path, turns: pd.DataFrame | None = None,
             constants: dict[str, float] | None = None, name: str = "main_tcr") -> pd.DataFrame:
    """TCR (%) per strategy x model, with an episode-bootstrap 95% CI; best per column in bold.
    With turns, a last row gives each model's mean step time; with constants, a footer line gives
    the constant-answer baselines."""
    strategies = [k for k in cfg.strategies if k in set(s["strategy"])]
    models = [k for k in cfg.models if k in set(s["model"])]
    columns = models + ["all"]
    values, cells = {}, {}
    for key in strategies:
        for model in columns:
            runs = s[s["strategy"] == key] if model == "all" else s[(s["strategy"] == key) & (s["model"] == model)]
            if runs.empty:
                values[key, model], cells[key, model] = np.nan, "--"
                continue
            low, high = cluster_bootstrap_mean(runs, "timely_correct", "episode", cfg.resamples, cfg.seed)
            values[key, model] = runs["timely_correct"].mean()
            cells[key, model] = (_pct(values[key, model]), _ci(low, high))
    frame = pd.DataFrame({m: [values[k, m] for k in strategies] for m in columns},
                         index=[cfg.strategy_name(k) for k in strategies])
    best = {m: frame[m].max() for m in columns}
    lines = []
    for key in strategies:
        row = [cfg.strategy_name(key)]
        for model in columns:
            cell = cells[key, model]
            if cell == "--":
                row.append(cell)
                continue
            number, ci = cell
            bold = not pd.isna(values[key, model]) and np.isclose(values[key, model], best[model])
            row.append((f"\\textbf{{{number}}}" if bold else number) + ci)
        lines.append(" & ".join(row) + " \\\\")
    header = "Strategy & " + " & ".join(_stack(cfg.model_name(m)) for m in models) + " & All \\\\"
    footer = []
    if turns is not None:
        steps = turns.merge(s[["run_id", "model"]], on="run_id")
        means = steps.groupby("model")["generation_ms"].mean() / 1000
        frame.loc["Mean step time (s)"] = [means.get(m, np.nan) for m in models] + [np.nan]
        footer.append("Mean step time (s) & " + " & ".join(f"{means.get(m, np.nan):.1f}" for m in models) + " & \\\\")
    if constants:
        footer.append(
            f"\\multicolumn{{{len(columns) + 1}}}{{l}}{{Constant answer: always proceed {_pct(constants['proceed'])}, "
            f"always replan {_pct(constants['replan'])}, always escalate {_pct(constants['escalate'])}}} \\\\")
    body = (
        "\\small\n\\setlength{\\tabcolsep}{3pt}\n"
        f"\\begin{{tabular}}{{l{'c' * len(columns)}}}\n\\toprule\n{header}\n\\midrule\n"
        + "\n".join(lines)
        + ("\n\\midrule\n" + "\n".join(footer) if footer else "")
        + "\n\\bottomrule\n\\end{tabular}\n"
    )
    label = f"tab:{name}"
    _write(out, name, _float(label, body, captions.get(label, ""), wide=True), frame)
    return frame


def supporting(s: pd.DataFrame, cfg: Config, captions: dict, out: Path) -> pd.DataFrame:
    strategies = [k for k in cfg.strategies if k in set(s["strategy"])]
    rows = []
    for key in strategies:
        runs = s[s["strategy"] == key]
        delivered = runs[runs["delivered"]]
        rows.append({
            "Strategy": cfg.strategy_name(key),
            "TCR": _pct(runs["timely_correct"].mean()),
            "Correct": _pct(runs["correct"].mean()),
            "Timely": _pct(runs["timely"].mean()),
            "$t_d$ (s)": "--" if delivered.empty else f"{delivered['t_d'].median():.1f}",
            "Obs.": f"{runs['observe_newer'].mean():.1f}",
            "Reas.": f"{runs['reason_again'].mean():.1f}",
            "Stale": _pct(runs["stale"].mean()),
            "Esc.": _pct((runs["class"] == "unnecessary_escalation").mean()),
            "None": _pct((~runs["delivered"]).mean()),
        })
    frame = pd.DataFrame(rows).set_index("Strategy")
    header = "Strategy & " + " & ".join(frame.columns) + " \\\\"
    lines = [" & ".join([name, *row]) + " \\\\" for name, row in zip(frame.index, frame.to_numpy())]
    body = (
        "\\small\n\\setlength{\\tabcolsep}{4pt}\n"
        f"\\begin{{tabular}}{{l{'r' * len(frame.columns)}}}\n\\toprule\n{header}\n\\midrule\n"
        + "\n".join(lines)
        + "\n\\bottomrule\n\\end{tabular}\n"
    )
    _write(out, "supporting", _float("tab:supporting", body, captions.get("tab:supporting", ""), wide=True), frame)
    return frame


def models(s: pd.DataFrame, turns: pd.DataFrame, cfg: Config, captions: dict, out: Path) -> pd.DataFrame:
    keys = [k for k in cfg.models if k in set(s["model"])]
    steps = turns.merge(s[["run_id", "model"]], on="run_id")
    rows = []
    for key in keys:
        runs = s[s["model"] == key]
        step = steps.loc[steps["model"] == key, "generation_ms"] / 1000
        tokens = steps.loc[steps["model"] == key, "input_tokens"]
        rows.append({
            "Model": cfg.model_name(key),
            "Step (s)": f"{step.mean():.2f} $\\pm$ {step.std():.2f}",
            "Tokens in": f"{tokens.median():,.0f}".replace(",", "\\,"),
            "TCR": _pct(runs["timely_correct"].mean()),
            "None": _pct((~runs["delivered"]).mean()),
            "Runs": f"{len(runs)}",
        })
    frame = pd.DataFrame(rows).set_index("Model")
    header = "Model & " + " & ".join(frame.columns) + " \\\\"
    lines = [" & ".join([name, *row]) + " \\\\" for name, row in zip(frame.index, frame.to_numpy())]
    body = (
        "\\setlength{\\tabcolsep}{4pt}\n"
        f"\\begin{{tabular}}{{l{'r' * len(frame.columns)}}}\n\\toprule\n{header}\n\\midrule\n"
        + "\n".join(lines)
        + "\n\\bottomrule\n\\end{tabular}\n"
    )
    _write(out, "models", _float("tab:models", body, captions.get("tab:models", ""), wide=False), frame)
    return frame


def differences(s: pd.DataFrame, cfg: Config, captions: dict, out: Path, name: str = "differences") -> pd.DataFrame:
    """H1: each adaptive strategy minus each fixed one, TCR in percentage points, paired by
    episode over all models; Holm-adjusted across all comparisons."""
    present = set(s["strategy"])
    adaptive = [k for k in cfg.adaptive if k in present]
    baselines = [k for k in cfg.strategies if k in present and k not in cfg.adaptive]
    results = []
    for a in adaptive:
        for b in baselines:
            r = paired_difference(s, "timely_correct", "strategy", a, b, "episode", cfg.resamples, cfg.seed)
            results.append({"a": a, "b": b, **r})
    if not results:
        return pd.DataFrame()
    adjusted = holm([r["p"] for r in results])
    lines, rows = [], []
    for r, p in zip(results, adjusted):
        diff = _signed(r["diff"]) if not pd.isna(r["diff"]) else "--"
        ci = f"[{_signed(r['low'])}, {_signed(r['high'])}]" if not pd.isna(r["low"]) else ""
        pv = "$<$0.001" if p < 0.001 else f"{p:.3f}"
        lines.append(f"{cfg.strategy_name(r['a'])} & {cfg.strategy_name(r['b'])} & {diff} & {ci} & {pv} \\\\")
        rows.append({"adaptive": r["a"], "baseline": r["b"], "diff": r["diff"], "low": r["low"],
                     "high": r["high"], "p": r["p"], "p_holm": p, "episodes": r["episodes"]})
    body = (
        "\\setlength{\\tabcolsep}{4pt}\n"
        "\\begin{tabular}{llrcr}\n\\toprule\n"
        "Strategy & vs. & $\\Delta$ (pp) & 95\\% CI & $p_{\\mathrm{Holm}}$ \\\\\n\\midrule\n"
        + "\n".join(lines)
        + "\n\\bottomrule\n\\end{tabular}\n"
    )
    frame = pd.DataFrame(rows)
    _write(out, name, _float(f"tab:{name}", body, captions.get(f"tab:{name}", ""), wide=False), frame)
    return frame


def _diff_cells(r: dict, p: float) -> tuple[str, str, str]:
    diff = _signed(r["diff"]) if not pd.isna(r["diff"]) else "--"
    ci = f"[{_signed(r['low'])}, {_signed(r['high'])}]" if not pd.isna(r["low"]) else ""
    pv = "--" if pd.isna(p) else ("$<$0.001" if p < 0.001 else f"{p:.3f}")
    return diff, ci, pv


def latency(kept: pd.DataFrame, cfg: Config, captions: dict, out: Path, delays: tuple[int, int]) -> pd.DataFrame:
    """H3: per strategy, TCR without and with the added delay, the change paired by episode over
    all models (bootstrap CI, Holm across strategies), and the steps taken per run."""
    low_delay, high_delay = delays
    strategies = [k for k in cfg.strategies if k in set(kept["strategy"])]
    results = []
    for key in strategies:
        runs = kept[kept["strategy"] == key]
        r = paired_difference(runs, "timely_correct", "added_delay_ms", high_delay, low_delay, "episode",
                              cfg.resamples, cfg.seed)
        at = {d: runs[runs["added_delay_ms"] == d] for d in delays}
        results.append({"strategy": key, **r,
                        **{f"tcr_{d}": at[d]["timely_correct"].mean() for d in delays},
                        **{f"late_{d}": (at[d]["class"] == "late").mean() for d in delays},
                        **{f"stale_{d}": at[d]["stale"].mean() for d in delays},
                        **{f"steps_{d}": at[d]["turns"].mean() for d in delays}})
    adjusted = holm([r["p"] for r in results])
    lines = []
    for r, p in zip(results, adjusted):
        r["p_holm"] = p
        diff, ci, pv = _diff_cells(r, p)
        lines.append(" & ".join([
            cfg.strategy_name(r["strategy"]), _pct(r[f"tcr_{low_delay}"]), _pct(r[f"tcr_{high_delay}"]), diff, ci, pv,
            f"{r[f'steps_{low_delay}']:.1f}\\,$\\to$\\,{r[f'steps_{high_delay}']:.1f}",
            f"{_pct(r[f'stale_{low_delay}'])}\\,$\\to$\\,{_pct(r[f'stale_{high_delay}'])}",
        ]) + " \\\\")
    d0, d1 = low_delay / 1000, high_delay / 1000
    header = (f"Strategy & $\\delta{{=}}{d0:g}$ & $\\delta{{=}}{d1:g}$\\,s & $\\Delta$ (pp) & 95\\% CI & "
              "$p_{\\mathrm{Holm}}$ & Steps & Stale \\\\")
    body = (
        "\\small\n\\setlength{\\tabcolsep}{3pt}\n"
        "\\begin{tabular}{lrrrcrcc}\n\\toprule\n" + header + "\n\\midrule\n"
        + "\n".join(lines)
        + "\n\\bottomrule\n\\end{tabular}\n"
    )
    frame = pd.DataFrame(results).set_index("strategy")
    _write(out, "latency", _float("tab:latency", body, captions.get("tab:latency", ""), wide=False), frame)
    return frame


def families(s: pd.DataFrame, cfg: Config, captions: dict, out: Path, reference: str = "immediate",
             compared: tuple[str, ...] = ("heuristic_time", "fixed_reobserve", "reason_only", "fixed_reason_observe")
             ) -> pd.DataFrame:
    """H2: within each episode family, each strategy minus the reference (immediate conclusion),
    TCR in percentage points paired by episode over all models; Holm across all comparisons.
    A family has only six episodes, so the intervals are wide."""
    fams = sorted(int(f) for f in s["family"].dropna().unique())
    results = []
    for fam in fams:
        runs = s[s["family"] == fam]
        for key in compared:
            if key not in set(runs["strategy"]):
                continue
            r = paired_difference(runs, "timely_correct", "strategy", key, reference, "episode",
                                  cfg.resamples, cfg.seed)
            results.append({"family": fam, "strategy": key, **r})
    adjusted = holm([r["p"] for r in results])
    lines = []
    for r, p in zip(results, adjusted):
        r["p_holm"] = p
        diff, ci, pv = _diff_cells(r, p)
        lines.append(f"F{r['family']} & {cfg.strategy_name(r['strategy'])} & {diff} & {ci} & {pv} \\\\")
    body = (
        "\\setlength{\\tabcolsep}{4pt}\n"
        "\\begin{tabular}{llrcr}\n\\toprule\n"
        f"Family & Strategy vs. {cfg.strategy_name(reference)} & $\\Delta$ (pp) & 95\\% CI & $p_{{\\mathrm{{Holm}}}}$ \\\\\n\\midrule\n"
        + "\n".join(lines)
        + "\n\\bottomrule\n\\end{tabular}\n"
    )
    frame = pd.DataFrame(results)
    _write(out, "families", _float("tab:families", body, captions.get("tab:families", ""), wide=False), frame)
    return frame

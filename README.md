# Reason, Observe, or Conclude? Timely Decisions of VLM-Based Robotic Agents in Changing Environments

**Project page: <https://norbertmarko.github.io/timely_vlm_agents/>**

- **Agent run results:** download the JSON files from this repository, in [`results/runs`](results/runs) (one file per run, 8,400 in total).
- **Recordings:** download all MCAP files from the [project page](https://norbertmarko.github.io/timely_vlm_agents/#recordings).

## Contents

| Path | Holds |
|---|---|
| `results/runs/<delay>/<model>/<strategy>/` | One JSON file per run: every step, the decision, and its score |
| `results/` | The tables, figures and numbers computed from the runs |
| `gt/` | The ground truth: what each recording shows, and the correct decision over time |
| `prompts/` | The goal, and the instructions and settings of each strategy |
| `analysis/` | The scoring, statistics and figures |
| `assets/go2_description/` | The robot model that the recordings load |

To compute the results again:

```bash
uv run python -m analysis.build
```

## BibTeX

```bibtex
@inproceedings{marko2027reason,
  author    = {Norbert Markó and Rudolf Krecht and Balázs Szőnyi},
  title     = {Reason, Observe, or Conclude? Timely Decisions of VLM-Based Robotic Agents in Changing Environments},
  booktitle = {},
  year      = {2027},
}
```

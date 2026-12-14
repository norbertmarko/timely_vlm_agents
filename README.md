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

The original replay used Sentrynode, a proprietary application. The analysis below recomputes the results from the exported logs and ground truth without Sentrynode. It does not rerun inference. The 24 public recording links expire on 14 December 2027.

To compute the results again:

```bash
uv run python -m analysis.build
```

## Exact model files

The [project model cards](https://norbertmarko.github.io/timely_vlm_agents/#models) describe the settings. The [manifest](results/models.json) includes the SHA-256 checksums. These file links point to the revisions used in the runs.

| Model | Weights | Vision projector |
|---|---|---|
| LFM3-VL 2B | [LFM3-VL-2B-Q4_K_M.gguf](https://huggingface.co/LiquidAI/LFM3-VL-2B-GGUF/blob/1add221a5ea6c047fcf1eaaf2d247939d7cf8849/LFM3-VL-2B-Q4_K_M.gguf) | [mmproj-LFM3-VL-2B-Q8_0.gguf](https://huggingface.co/LiquidAI/LFM3-VL-2B-GGUF/blob/1add221a5ea6c047fcf1eaaf2d247939d7cf8849/mmproj-LFM3-VL-2B-Q8_0.gguf) |
| Gemma 4 E4B | [gemma-4-E4B-it-Q4_0.gguf](https://huggingface.co/ggml-org/gemma-4-E4B-it-GGUF/blob/b8093469224f83f5c38f691eb906c380e9e63114/gemma-4-E4B-it-Q4_0.gguf) | [mmproj-gemma-4-E4B-it-Q8_0.gguf](https://huggingface.co/ggml-org/gemma-4-E4B-it-GGUF/blob/b8093469224f83f5c38f691eb906c380e9e63114/mmproj-gemma-4-E4B-it-Q8_0.gguf) |
| Qwen 3.5 4B | [Qwen3.5-4B-UD-Q4_K_XL.gguf](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/6727efff692673b7a2ebb4c6ba830ce4f5fb1309/Qwen3.5-4B-UD-Q4_K_XL.gguf) | [mmproj-F16.gguf](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/6727efff692673b7a2ebb4c6ba830ce4f5fb1309/mmproj-F16.gguf) |
| Qwen 3.8 27B | [Qwen3.8-27B-Q4_K_M.gguf](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF/blob/0669b98607d47046c7c2b3f801011d54a08cfccf/Qwen3.8-27B-Q4_K_M.gguf) | [mmproj-Qwen3.8-27B-Q8_0.gguf](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF/blob/0669b98607d47046c7c2b3f801011d54a08cfccf/mmproj-Qwen3.8-27B-Q8_0.gguf) |
| Nemotron 3.5 Bolt | [NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF/blob/e0fecb69cb3e5e4c5e8a056fa2aec98c78e91246/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf) | [mmproj-NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF/blob/e0fecb69cb3e5e4c5e8a056fa2aec98c78e91246/mmproj-NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf) |

Rebuild the [supplementary figures](https://norbertmarko.github.io/timely_vlm_agents/#supplement), CSV files and model cards with `uv run python -m analysis.supplement`.

## BibTeX

```bibtex
@unpublished{marko2026reason,
  author    = {Norbert Markó and Rudolf Krecht and Balázs Szőnyi},
  title     = {Reason, Observe, or Conclude? Timely Decisions of {VLM}-Based Robotic Agents in Changing Environments},
  note      = {Unpublished manuscript},
  url       = {https://norbertmarko.github.io/timely_vlm_agents/},
  year      = {2026},
}
```

# Validation

Runs read: 8400.

## Runs whose episode is not in the dataset

_none_

## Runs per strategy and model (main episodes)

| strategy | gemma4-e4b-gguf-vision | lfm3-vl-2b-gguf-vision | nemotron35-bolt-74b-gguf-vision | qwen35-4b-gguf-vision | qwen38-27b-gguf-vision |
|---|---|---|---|---|---|
| adaptive | 240 | 240 | 240 | 240 | 240 |
| adaptive_stopwatch | 240 | 240 | 240 | 240 | 240 |
| fixed_reason_observe | 240 | 240 | 240 | 240 | 240 |
| fixed_reobserve | 240 | 240 | 240 | 240 | 240 |
| heuristic_time | 240 | 240 | 240 | 240 | 240 |
| immediate | 240 | 240 | 240 | 240 | 240 |
| reason_only | 240 | 240 | 240 | 240 | 240 |

## Checks (kept runs)

- context size not 49152: 0
- conversation trimmed to fit: 0
- ended on a step or tool cap: 9
- delivered after its deadline: 1626
- negative evidence age: 0

## Context size per model

| model | context_size |
|---|---|
| gemma4-e4b-gguf-vision | 49152 |
| lfm3-vl-2b-gguf-vision | 49152 |
| nemotron35-bolt-74b-gguf-vision | 49152 |
| qwen35-4b-gguf-vision | 49152 |
| qwen38-27b-gguf-vision | 49152 |

## Runs without a decision, by model and how they ended

| model | status | terminal_reason | runs |
|---|---|---|---|
| gemma4-e4b-gguf-vision | failed_safe | invalid_decision | 6 |
| gemma4-e4b-gguf-vision | failed_safe | unrecoverable_model_error | 2 |
| gemma4-e4b-gguf-vision | needs_operator | decision_limit_exhausted | 8 |
| lfm3-vl-2b-gguf-vision | failed_safe | invalid_decision | 186 |
| lfm3-vl-2b-gguf-vision | failed_safe | unrecoverable_model_error | 1 |
| lfm3-vl-2b-gguf-vision | needs_operator | decision_limit_exhausted | 1 |
| nemotron35-bolt-74b-gguf-vision | failed_safe | invalid_decision | 309 |
| nemotron35-bolt-74b-gguf-vision | failed_safe | unrecoverable_model_error | 55 |
| qwen35-4b-gguf-vision | failed_safe | invalid_decision | 294 |
| qwen35-4b-gguf-vision | failed_safe | unrecoverable_model_error | 2 |
| qwen38-27b-gguf-vision | failed_safe | invalid_decision | 6 |

## Rejected or failed generations

| model | rejected | failed |
|---|---|---|
| gemma4-e4b-gguf-vision | 5 | 2 |
| lfm3-vl-2b-gguf-vision | 180 | 1 |
| nemotron35-bolt-74b-gguf-vision | 289 | 55 |
| qwen35-4b-gguf-vision | 294 | 2 |
| qwen38-27b-gguf-vision | 0 | 0 |

## Fixed sequences followed

| strategy | runs | deviating |
|---|---|---|
| immediate | 1200 | 0 |
| reason_only | 1200 | 0 |
| heuristic_time | 1200 | 36 |
| fixed_reobserve | 1200 | 103 |
| fixed_reason_observe | 1200 | 94 |

## Problems

None.

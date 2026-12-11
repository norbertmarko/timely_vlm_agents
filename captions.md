# Captions

One caption per figure and table, under its LaTeX label. Tables take their caption from here when
they are generated; for figures, paste the text into `\caption{}` under `\includegraphics`.
Keep numbers out of captions: they change as runs are added.

## fig:tcr_by_strategy
Timely correct rate (TCR) per decision strategy: the share of runs whose decision was correct when it was delivered and arrived within the deadline. Large dots pool all models and episodes, with 95\% confidence intervals from an episode-level cluster bootstrap; small markers give each model's TCR.

## fig:family_heatmap
TCR (\%) per strategy and episode family, pooled over models. Families: evidence sufficient and straightforward, sufficient but hard to interpret, insufficient at the trigger but informative later, and insufficient throughout.

## fig:correct_by_time
Share of runs that have delivered a correct decision by each time after the trigger, per strategy. A curve that rises early decides quickly; its height at the right edge is the share correct by the deadline.

## fig:outcome_breakdown
How each strategy's runs ended: correct and within the deadline, correct but late, wrong (the outcome contradicts the scene when delivered), unsupported (proceed or replan while the scene did not yet support either), needless escalation to the operator although the episode became decidable, and no valid decision.

## fig:timeline_P5
Every run of episode P5, in which the doorway clears and, about 4~s later, a cart with a \textit{Route closed} sign is moved into view. Each row is one model, in the column order of Table~\ref{tab:main_tcr}, with its five runs on top of each other. Shading: what the scene supports; dashed line: deadline. Runs without a valid decision have no end marker.

## fig:model_tradeoff
Per model, the median generation time of one decision step against TCR over all strategies, with 95\% episode-bootstrap confidence intervals.

## fig:tcr_by_delay
Effect of latency: TCR per strategy without added delay and with 2\,s added to every step, pooled over models, with 95\% confidence intervals from an episode-level cluster bootstrap.

## tab:main_tcr
Timely correct rate (\%) per strategy and model without added delay, with 95\% confidence intervals from an episode-level cluster bootstrap. The best strategy for each model is in bold. Constant answers are given at the trigger without a model and serve as a reference.

## tab:main_tcr_delay2
Timely correct rate (\%) per strategy and model with 2\,s added to every step, with 95\% confidence intervals from an episode-level cluster bootstrap. The best strategy for each model is in bold. Step times exclude the added delay.

## tab:supporting
Supporting metrics per strategy, pooled over models (\% of runs unless stated). Correct: correct when delivered, regardless of the deadline. Timely: delivered within the deadline. $t_d$: median delivery time after the trigger. Obs., Reas.: mean new observations and extra reasoning steps per run. Stale: the decision matched the newest evidence the agent saw but no longer the scene. Esc.: needless escalation. None: no valid decision.

## tab:models
Per model: generation time per decision step (mean $\pm$ standard deviation), median prompt tokens per step, TCR over all strategies, share of runs without a valid decision, and number of runs.

## tab:differences
Difference in TCR (percentage points) between each adaptive strategy and each fixed strategy without added delay, paired by episode and pooled over models, with 95\% bootstrap confidence intervals and Holm-adjusted $p$-values.

## tab:differences_delay2
As Table~\ref{tab:differences}, with 2\,s added to every step.

## tab:latency
Effect of 2\,s added to every step, per strategy and pooled over models: TCR (\%) at both delays, the change in percentage points paired by episode with 95\% bootstrap confidence intervals and Holm-adjusted $p$-values, the mean steps per run, and the share of stale decisions (\%).

## tab:families
Change in TCR (percentage points) against immediate conclusion within each episode family, without added delay, paired by episode and pooled over models, with 95\% bootstrap confidence intervals and Holm-adjusted $p$-values. Each family has six episodes, so the intervals are wide.

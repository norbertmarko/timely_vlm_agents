# Ground truth

One file per recording, named like its MCAP file. P1 to P6 and S7 to S24 are the 24 episodes of the
paper; the `-alt` takes are extra recordings that no result uses.

| Field | Meaning |
|---|---|
| `family` | What the evidence is like when the agent is triggered: 1 sufficient and straightforward, 2 sufficient but hard to interpret, 3 insufficient but informative later, 4 insufficient throughout. Empty for the extra takes |
| `recording_start_ns` | Start of the recording (MCAP log time, in nanoseconds) |
| `trigger_s` | When the agent is triggered |
| `timeline` | The decision that the scene supports over time |

Times are in seconds from the start of the recording and precise to about 0.2 s. An interval includes
`from_s` but not `to_s`.

| Label | The scene supports |
|---|---|
| `PROCEED_CURRENT_ROUTE` | Proceeding through the doorway |
| `REPLAN_ROUTE` | Taking another route |
| `UNRESOLVED` | Neither, for example because something is being moved into or out of the scene |

A decision to proceed or replan is correct if it matches the label when it is delivered. Escalating to
the operator is correct only if the label is `UNRESOLVED` from the trigger until the deadline, 18 s later.

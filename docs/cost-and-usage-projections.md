# cost and usage projections

status: scenario-only. the first fixture rows are measured (see
`docs/fleet-field-notes.md`), but bulk cost still has no measured usage,
so every number below is an estimate labeled with its source. measured
rows replace estimates as runs land.

## what a finished task could cost

no per-token price applies to the local serve: the cost is gpu time on
rocm-aibox, plus the one-time weight fetch. the hosted path bills per
token where offered; no hosted rate is recorded here yet.

## scenario: one fixture run through the supervisor

- weights: q4_k_m text build about 17.3 gb on host, plus mmproj for the
  future vision arm (readme, official.md).
- shape: on-demand llama.cpp behind the supervisor at 127.0.0.1:8181,
  context 4096, gpu lock with idle teardown.
- measured 2026-12-13 (cpu-only): reference leg wall 265.0s for 64
  completion tokens (0.24 tok/s over wall, 0.28 decode); backend resident
  16.2 gib sampled during the paired base leg. still null: startup
  seconds, gpu memory, and therefore cost per done task.
- reference point, not a lab row: press-measured dflash about 90 tok/s
  on unknown hardware (builder-center-1.md). do not quote it as ours.

## rules for replacing estimates

- one change per run; the first fixture run fixes the seed and records
  startup, memory, throughput, and cost.
- unknown stays null. a projection is never quoted as a measurement.
- the supervisor stays the serving layer; this repo measures against it
  and never copies it (see the boundary section in the readme).

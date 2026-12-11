# cost and usage projections

status: scenario-only. the first fixture rows are measured (see
`docs/fleet-field-notes.md`), but bulk cost still has no measured usage,
so every number below is an estimate labeled with its source. measured
rows replace estimates as runs land.

## what a finished task could cost

no per-token price applies to a self-hosted serve: the cost is instance
time, plus the one-time weight fetch. the hosted path bills per token
where offered; no hosted rate is recorded here yet.

## ec2 spec: preferred test host from 2026-12-13

rocm-aibox is in use by other workloads. do not run glimmer tests there
from 2026-12-13 on; the rows above were measured there before this rule.
spec only here — no instance is launched by this change.

- candidate: `g6.2xlarge` in us-west-2, on-demand usd 0.9776 per hour
  (aws price list api, checked 2026-12-13): 8 vcpu, 32 gib ram, 1x nvidia
  l4 with 24 gb. the 16.76 gb q4_k_m weights plus 4096 context kv cache
  fit the 24 gb card with headroom.
- smaller option: `g6.xlarge` usd 0.8048/h (4 vcpu, 16 gib, same l4).
  the 16 gib ram is tight against a 17 gb weight file during load, so
  `g6.2xlarge` is the spec pick.
- storage: 50 gb gp3 estimate for weights, runtime, and run logs (price
  not separately checked; label estimate until priced).
- shape: one instance per run, llama.cpp cuda build or vllm, fixture
  first with startup, memory, tokens per second, and cost recorded,
  then terminate in the same run. tokens per second on an l4 is
  unmeasured: null until a run lands.
- account fit: us-west-2 ai workloads account per the house aws map;
  launching is a separate decision, not part of this spec.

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

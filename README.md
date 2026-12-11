# getting to know meta muse glimmer open

a place to learn the meta muse glimmer 30b open weights the same way [ergo](https://github.com/BryanChasko/ergo) learns amazon ergo: small tasks, measured cost, committed run logs.

status: first measured runs landed 2026-12-13 in [runs/](runs/README.md) (fixture pass plus paired base-fail qualification). bulk use is still unproven; cost and gpu memory stay null until a run records them.

## start with the hosting bill, then the agent loop

1. hosting paths and their bills: local gpu hours vs hosted tokens, including idle cost.
2. one agent turn: the model asks for a tool, the harness runs it, and the test result decides whether the job is done.
3. limits and workarounds: context, output, and serving limits with the fix for each.

the files in [runs/](runs/README.md) are evidence for measured figures, not the tutorial.

## the model: glimmer 30b open weights

| fact        | value                                                                                                                                     |
| ----------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| weights     | muse glimmer 30b, [model card](https://huggingface.co/meta-models/Muse-Glimmer-30B), [meta page](https://dev.meta.ai/models/muse-glimmer) |
| local shape | 17.3 gb q4_k_m text gguf, served locally over 127.0.0.1:8181 in the heraldstack stack                                                     |
| serving     | on-demand llama.cpp with hipblas, context 4096 in the current supervisor; hosted where offered                                            |
| input       | text in, text out for this lab; the model reads images but no mmproj is deployed here                                                     |
| license     | apache 2.0 for all artifacts, including commercial use                                                                                    |

open questions this repo will close with runs: throughput on one rocm node, context that survives a long agent loop, and cost per finished task vs hosted spark and bedrock nova.

## agent jobs: small tasks finish, unsplit tasks stall

each job gets its own git worktree and repeats three steps, copied from ergo:

1. send the task, the conversation so far, and a tool list through the model api.
2. receive a tool call back: a tool name and its arguments.
3. run that tool in the worktree and send its output back as the next message.

one round is a turn. a job ends when the model calls `finish`, or blocks at its turn limit. only the target repo's tests, checks, and gate count as a pass. the local supervisor stays a serving layer; the lab harness stays the judge.

## what is here

| path                                 | what it is                                                                      |
| ------------------------------------ | ------------------------------------------------------------------------------- |
| `glimmer_lab/`                       | python harness: fixed tool allowlist, worktree loop, verifier-gated finish      |
| `evals/tasks.json`                   | fixture tracks with base-fail and reference-pass qualification                  |
| `tests/`                             | offline checks; no live model calls in `bin/check`                              |
| `docs/references/`                   | one file per source, with findings and conflicts                                |
| `docs/fleet-field-notes.md`          | metered rows from runs                                                          |
| `docs/cost-and-usage-projections.md` | scenario-only costs until runs measure                                          |
| `runs/`                              | ledger `calls.jsonl` and `tasks.jsonl`, redact at write, null never zero        |
| `bin/check`                          | ruff format check plus ruff check plus pytest plus runlog check plus shellcheck |

## local serving notes

the heraldstack stack runs glimmer on demand at 127.0.0.1:8181 behind a supervisor with gpu lock and idle teardown. this repo does not replace that layer. it measures against it: startup seconds, memory, tokens per second, and cost per done task.

## supervisor boundary

the supervisor, the gpu lock, the idle teardown, and the weight files
live in heraldstack-firecracker `muse-code/glimmer/` and are owned there.
this repo owns the lab side only: the harness, the evals, the references,
and the ledger. do not copy supervisor code or weights into this repo;
link to it and record its state (healthz, backend log line) in the run
manifest instead.

## rules

- fixture first, no live calls in check.
- redact at write, block secrets and profanity at push.
- unknown is null, never zero.
- one change per run.

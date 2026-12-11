# status

## 2026-12-10 scaffold

- created from [ergo](https://github.com/BryanChasko/ergo) shape: README decision-first, `glimmer_lab` harness, `evals/tasks.json` fixture tracks, `tests/`, `bin/check`, `docs/references/`, `runs/` ledger.
- local serving stays in heraldstack-firecracker `muse-code/glimmer/` (supervisor, env, health checks). this repo measures against it, not instead of it.
- owed: first fixture run, first local tokens-per-second and memory row, references filled from the meta open-weight-models page and the glimmer model card.
- live: none. no runs yet, no costs published.

## 2026-12-11 populate

- read the real sources into `docs/references/official.md`: the hugging face model card and the meta developer portal page. license corrected to apache 2.0, multimodal input noted against the local text-only deployment.
- new `glimmer_lab/serving.py`: openai-compat chat client for 127.0.0.1:8181 with card sampling defaults, retryable 503 gpu-lock handling, and metered-row math. offline tests in `tests/test_serving.py`, no live calls in check.
- evals fixture track carries seed 20261211, the local endpoint, and local-metered metrics; second planned local-smoke track added.
- new `docs/fleet-field-notes.md`, status planned, null-until-measured tables.
- supervisor probe: `GET /healthz` 200, backend idle (on-demand). fixture live run attempted and blocked: `POST /v1/chat/completions` returns 503, backend log shows the `Q4_K_M` gguf missing on the host (only mmproj plus cache metadata remain). re-fetching weights is supervisor-owner work in heraldstack-firecracker; this repo stays planned with nulls until serving is restored.
- pr open 2026-12-11 as #1.
- 2026-12-11 harness increment WI-6/WI-7: runlog upgraded to redact, secrets, profanity, ledger, summary, and scrub; cli gained offline config, ledger, summary, and check; run ledger built at zero rows; bin/check runs the runlog gate; 21 tests pass.
- 2026-12-11 fleet and context WI-4/WI-5: fleet runner with budget, resume, truncation gate, audit, and parallel sweep against the supervised endpoint; serving Reply gained stop_reason parsed from finish_reason; context staging with excerpt hashes and guards; bin/check green, 29 tests pass.
- 2026-12-11 agent loop WI-3: same turn loop as spark, capped at 4096 to match the supervised context; bin/check green, 34 tests pass.
- 2026-12-11 evals WI-9: three tracks (fixture, local smoke, paired reference) plus run-once and execute-gated rules; schema test guards version, rules, and per-track acceptance and metrics; bin/check green, 35 tests pass.
- 2026-12-12 docs WI-10/WI-11/WI-14: builder-center-1 with 4 community sources, findings reconciled (press throughput not quoted as lab rows), projections scenario-only with nulls, readme gained a supervisor boundary section; bin/check green.
- 2026-12-13 docs WI-10: builder-center-2 with 3 more community sources (artifact list, 24gb claim kept labeled, release facts); evals fixture hello-world scaffolded with a resolve-to-files test; first run still blocked (supervisor 503, text gguf absent); bin/check green, 36 tests pass.
- 2026-12-13 parity WI-13: stop_reason assertion added to match spark coverage; spark took the local cost helpers. only intentional diffs remain (endpoint shape, 4096 cap, supervisor notes); bin/check green, 35 tests pass.
- 2026-12-13 WI-12 first measured run: fixture-hello-world-20261213-r1 PASS. reply exactly fixture-ok, stop reason stop, 62 in and 64 out, wall 265.0s (prompt 34.0s at 1.83 tok/s, decode 231.0s at 0.28 tok/s, cpu-only). cost and memory stay null; context hash recorded. ledger rebuilt with 1 call and 1 task row.
- 2026-12-13 WI-9 paired qualification: fixture-paired-20261213-r1 base leg FAILS as required (max_tokens 1, reply " to", stop length, 8.6s wall with 57 cached prompt tokens). reference passes, so the fixture discriminates. backend peak resident 16.2 gib sampled during the leg. ledger holds both runs.
- 2026-12-13 WI-11 field notes go active: metered rows for both runs, weights source corrected (meta-models k-quant, 16,756,683,904 bytes on disk), supervisor boundary restated (-ngl 0 untouched); bin/check green.
- 2026-12-13 weight restore: fetched the 17gb k-quant text gguf (16,756,683,904 bytes, byte-exact) to the supervisor env path. backend loads it then exits mid-queue on cpu (-ngl 0, 0.05 to 0.24 tok/s); an early fixture post returned 502 proxy failure. superseded same day by the measured pass above; backend stability on later requests and gpu offload remain supervisor-owner work.
- 2026-12-13 local-smoke fleet run: fixture-local-smoke-20261213-r1 PASS 2 of 2 at max_tokens 256 (both replies exactly fixture-ok, stop). first invocation at 64 hit length on both tasks after two 503s during backend start; all 6 attempts logged, successful legs 547.4s wall and 248 tokens. startup and resident not sampled this run; cost null. ledger holds 8 call rows and 2 task rows.
- 2026-12-13 host rule: rocm-aibox is in use, no further glimmer tests there. spec moves to ec2 `g6.2xlarge` us-west-2 (usd 0.9776/h on-demand checked same day) in `docs/cost-and-usage-projections.md`; spec only, nothing launched.

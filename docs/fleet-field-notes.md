# glimmer fleet field notes

status: planned
date: 2026-12-11
owner: glimmer-lab

metered behavior of muse glimmer 30b served on demand on rocm-aibox. a reader with no local checkout history can follow this file alone. story told in [readme](../README.md). this file carries the metered rows behind the readme.

no private paths or account ids appear here. the call and task rows behind every number below are committed under `runs/` and rolled up in `runs/ledger/`. unknown is null, never zero.

## what serves glimmer here

- weights: `bartowski/Muse-Glimmer-30B-GGUF`, file `Muse-Glimmer-30B-Q4_K_M.gguf`, 17.31 gb. the 3.85 gb mmproj vision file was not downloaded, so this deployment is text only until an mmproj build lands.
- engine: llama.cpp hipblas build (`~/src/llama.cpp` @ `62acc89`), served through the on-demand supervisor at `http://127.0.0.1:8181`, openai-compat `POST /v1/chat/completions`. supervisor health at `GET /healthz`.
- locked split: `-ngl 13`, context 4096, about 11.64 gb vram with the 0.6 gb system margin held. cold start about 8 s. currently the supervisor runs `GLIMMER_NGL=0` (cpu only) after a rocm hang at 8.18 gb with ngl 13; flip back to 13 only after revalidation per the supervisor readme.
- ownership boundary: the supervisor, gpu lock, and idle teardown live in heraldstack-firecracker `muse-code/glimmer/`. this repo measures against the endpoint and never copies supervisor code.
- sampling: temperature 1.0, top_p 0.95, top_k 64, reasoning strength as a system-prompt line. see `glimmer_lab/serving.py` defaults.

## levers that move a local run

1. reasoning strength: low or medium for short fixture work, high or xhigh for agent loops. the prompt carries it, not a sampler field.
2. output budget: set `max_tokens` per task class. truncation on a tool call means raise the budget, not retry unchanged.
3. context: stage the exact files the run needs and name them in the prompt. local context is 4096 tokens; discovery search burns it fast.
4. parallelism with a budget: one token and vram budget per fleet. the gpu lock serializes against fc-pool transcription; a 503 means retry later, not failure.
5. verifier at the tool boundary: the harness runs, a local test decides, and only then does the next turn start.

## measured rows

none yet from this lab. the supervisor team measured on this host: about 0.6 tok/s generation (cpu-bound, all splits), 7 to 8 s cold load, 11.64 to 11.68 gb vram while serving at ngl 13, teardown to baseline after 300 s idle, and 503 serialization while `gpu_lock` is held. those rows live in the supervisor readme, not in `runs/` here, so they stay estimates until this lab reproduces them.

blocked attempt 2026-12-11: `POST /v1/chat/completions` returned 503 in 3.1 s with `llama-server exited during startup`. the backend log shows `failed to open GGUF file ... Muse-Glimmer-30B-Q4_K_M.gguf (No such file or directory)`. the host weights directory holds only the mmproj file plus cache metadata, so no completion ran and no row was written. restoring the 17.31 gb text gguf is supervisor-owner work; this file stays planned with nulls until then.

| run                 | wall_s | startup_s |  in | out | tok/s | vram_gb | cost_usd | context_sha256 |
| ------------------- | -----: | --------: | --: | --: | ----: | ------: | -------: | -------------- |
| fixture hello-world |   null |      null |   - |   - |  null |    null |     null | null           |

## maxTokens floor rules

planned, unproven on this endpoint:

- short fixture and chat calls start at `max_tokens` 1024.
- long code or report tasks start at 16384 and double to 32768 on a truncation stop, then block.
- every task class states its budget explicitly; never rely on a server default.

## cost shape

local cost is wall time on one card, not tokens. `glimmer_lab/serving.py` exposes `local_cost_usd` with a caller-supplied gpu hour rate and `cost_usd` with caller-supplied token rates for hosted arms. no rate is baked in; the first measured row picks the convention and records the rate it used.

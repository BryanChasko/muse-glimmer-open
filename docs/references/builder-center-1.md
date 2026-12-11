# community writing on muse glimmer open, part 1

community writing, not meta documentation. when a post and a meta page
disagree, the meta page wins. when either disagrees with a measured run in
`runs/`, the run is reported next to the published figure. read 2026-12-12
via search snippets; full bodies not re-read.

## hugging face blog: muse glimmer announcement

- url: https://huggingface.co/blog/muse-glimmer
- summary: the canonical announcement: local, agentic, multimodal, open
  source. benchmark table against gemma4-31b and qwen3.6-27b, day-0
  llama.cpp support.
- facts: general agentic mcp-atlas 75.5 vs 54.2 (gemma) and 62.5 (qwen).
  serve with `llama serve -hf meta-models/Muse-Glimmer-30B-GGUF`.
- conflicts: matches the model card values in official.md.

## byteiota local agent review

- url: https://byteiota.com/meta-muse-glimmer-30b-local-agent/
- summary: local-run review: apache 2.0, fully ungated, commercial use
  permitted. needs llama.cpp build b10353 or newer.
- facts: swe-bench verified 76.0, swe-bench pro 51.2, aime 2026 94.7.
  vram 17 to 24 gb for the 4-bit build.
- conflicts: none with official.md; the 17 gb floor matches the
  k-quant-17gb card figure.

## s5 labs runtime roundup

- url: https://s5labs.io/resources/insights/meta-muse-glimmer-30b-apache-single-gpu/
- summary: runtime support roundup: vllm, sglang, transformers, llama.cpp,
  ollama, lm studio, executroch for mobile and edge, plus openclaw-style
  agent frameworks.
- facts: peer group gemma4-31b and qwen3.6-27b; mcp-atlas 75.5 vs 54.2
  and 62.5.
- conflicts: mobile and edge figures describe hardware this lab does not
  have; only rocm-aibox rows count here.

## bestaitoolrank review with dflash measurement

- url: https://www.bestaitoolrank.com/reviews/muse-glimmer-30b-review/
- summary: agent-focused review: 128k context, gguf quants down to 8 to
  10 gb vram, dflash acceleration measured about 90 tok/s vs about 45
  without, a clean 2x with no visible quality loss.
- facts: dflash about 90 tok/s vs about 45 tok/s. release august 10, 2026.
- conflicts: the 90 tok/s figure is press-measured on unknown hardware,
  not a lab row; do not quote it against supervisor numbers.

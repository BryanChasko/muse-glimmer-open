# references

an archive of published sources on meta muse glimmer open, read before each run. each source has its own entry (url, summary, facts with numbers, conflicts with the readme).

- [official sources](official.md): meta model cards, dev portal page, api docs.
- [community writing, part 1](builder-center-1.md): 4 community reviews and roundups.
- [community writing, part 2](builder-center-2.md): 3 community briefs and notes.
- builder center posts: community writing, not meta documentation. when a post and a meta page disagree, the meta page wins.

to add a source: append an entry in the same format, then update the findings below if it changes one.

## findings across sources

read 2026-12-11 and 2026-12-12, from [official sources](official.md) and
[community writing](builder-center-1.md). two measured fixture runs landed
2026-12-13; their rows live in `docs/fleet-field-notes.md`, not here. press
scores below stay quoted as published until this lab measures them.

- glimmer 30b is dense (about 29.6b) plus a 1.8b perception encoder,
  apache 2.0, text plus image in, text out, 131072-token context.
- local floors agree across sources: 4-bit build in 17 to 24 gb vram;
  day-0 llama.cpp, plus vllm, sglang, ollama, lm studio at launch.
- press-reported agent scores: mcp-atlas 75.5, swe-bench verified 76.0,
  swe-bench pro 51.2. quoted as published until runs/ measures otherwise.
- press throughput figures (up to about 90 tok/s with dflash on unknown
  hardware) are not lab rows; only rocm-aibox rows count here.
- artifact list confirmed twice: bf16, two 4-bit variants, dflash head,
  frozen encoder, separate gguf repo. the 24gb envelope claim is vendor
  word, not a measurement. release was august 10, 2026, apache 2.0.

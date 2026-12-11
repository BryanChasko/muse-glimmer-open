# community writing on muse glimmer open, part 2

community writing, not meta documentation. when a post and a meta page
disagree, the meta page wins. when either disagrees with a measured run in
`runs/`, the run is reported next to the published figure. read 2026-12-13
via search snippets; full bodies not re-read.

## lesbass release brief: artifacts and benchmark table

- url: https://news.lesbass.com/articles/meta-muse-glimmer-30b-apache-agentic-local/
- summary: release brief with the full benchmark table and artifact list:
  bf16 weights, two 4-bit variants, dflash drafter head, frozen perception
  encoder, separate gguf repo for llama.cpp.
- facts: artifacts bf16, two 4-bit variants, dflash head, frozen encoder.
  gguf repo `meta-models/Muse-Glimmer-30B-GGUF`. swe-bench verified 76.0,
  swe-bench pro 51.2, mcp-atlas 75.5, gaia2 43.3.
- conflicts: none with official.md; the 4-bit variant count matches the
  card.

## aiweekly launch note: 24gb envelope claim

- url: https://aiweekly.co/alerts/meta-releases-muse-glimmer-30b-open-weights-for-local-agents
- summary: launch note: one shipped quantization targets a 24gb vram
  envelope with about 1 percent claimed quality loss.
- facts: 24gb envelope, about 1 percent quality loss claimed. scores
  repeated: 75.5 mcp-atlas, 51.2 swe-bench pro, 76.0 verified, 94.7
  aime 2026, 83.5 gpqa diamond.
- conflicts: the 1 percent loss is a vendor claim, not a lab row.

## mr-technology release brief: what llama 4 should have been

- url: https://Mr.technology/payloads/meta-muse-glimmer-30b-local-agentic-multimodal-august-2026
- summary: release-day brief (august 10, 2026): apache 2.0, dense 30b,
  multimodal vision plus video, hybrid attention, dflash drafter, day-0
  support in transformers, llama.cpp, and vllm.
- facts: release 2026-08-10. dense 30b (not moe), hybrid attention,
  dflash drafter. day-0 transformers, llama.cpp, vllm.
- conflicts: none with official.md; dense-vs-moe contrast with spark is
  architecture, not a quality ranking.

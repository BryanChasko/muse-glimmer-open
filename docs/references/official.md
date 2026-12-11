# official sources on muse glimmer open

read 2026-12-11.

## muse glimmer model card (canonical)

- url: https://huggingface.co/meta-models/Muse-Glimmer-30B
- type: model card
- summary: the canonical card for glimmer 30b from meta superintelligence lab, released august 2026. it covers the dense architecture with a dedicated perception encoder, local deployment targets, speculative decoding with a dflash drafter, benchmark scorecards against gemma4-31b and qwen3.6-27b, sampling best practices, safety evaluations, and released artifacts.
- glimmer facts:
  - about 29.6b dense parameters plus a 1.8b vit-g/14 perception encoder (50 layers, width 1536, patch 14); 52 layers, hidden 6656, gqa 32 query over 2 kv heads, sliding window 2048 with every fourth layer global, rope theta 500000 on local layers only.
  - input text plus image, output text. max 4096 visual tokens per image. audio is out of scope.
  - context length 131072 or more. knowledge cutoff january 4, 2026.
  - license apache 2.0 for all artifacts, including commercial use. usage policy at `USAGE_POLICY.md` beside the card.
  - sampling best practice: temperature 1.0, top_p 0.95, top_k 64.
  - reasoning strength low, medium, high, or xhigh, set as a system-prompt line `Reasoning strength: <value>`. high or xhigh for complex problem solving, coding, and agentic tasks.
  - quantization ladder: full precision for 64 gb vram, k-quant-dynamic for 32 gb (0.2 percent degradation), k-quant-17gb for 24 gb (1.0 percent degradation). degradation averaged over 15 benchmarks.
  - dflash drafter: 5 layers, block size 16, hidden feature taps at target layers 1, 13, 25, 37, 49. measured with speculation: 233.4 tok/s on rtx 5090 (3.1x), 37.8 tok/s on m4 max, 50.2 tok/s on m5 max.
  - agentic scores: mcp-atlas 75.5, deepsearch qa 74.6, swe-bench verified 76.0, swe-bench pro 51.2, terminalbench 2.1 51.7, aime 2026 94.7. behind qwen3.6-27b on swe-bench verified (77.2), terminalbench (60.7), and osworld-verified (75.6 vs 65.9).
  - artifacts: bf16 weights, two 4-bit variants, dflash drafter head, frozen perception encoder.
  - citation asks for arxiv 2610.24628.
- conflicts:
  - license is apache 2.0, not a meta open-weights license. the scaffold readme said meta open-weights license; fixed 2026-12-11.
  - the model is multimodal (text plus image in). this lab serves text only until an mmproj build lands; local text-only is a deployment limit, not a model limit.
  - training context is 131072 tokens. the local supervisor runs context 4096; long-horizon agent context above that is unproven here.

## meta developer portal glimmer page

- url: https://dev.meta.ai/models/muse-glimmer
- type: vendor product page
- summary: meta's developer page for glimmer: 30b parameters, apache 2.0, single-gpu local target, tuned for tool use, long tasks, and failure recovery. it repeats the card benchmark table and lists where to run: hugging face, ollama (`ollama run muse-glimmer`, 18 gb 4-bit build), unsloth, lm studio, fireworks, together.ai, openrouter.
- glimmer facts:
  - positioning: always-on local agents on a single consumer gpu or mac.
  - launch runtime partners: vllm, sglang, llama.cpp, ollama, lm studio, executroch, plus hosted fireworks, together.ai, openrouter.
  - benchmark table matches the model card values above.
- conflicts:
  - the scaffold stub cited `https://developers.meta.ai/open-weight-models`. that host does not resolve and the path 404s on the live portal. the current canonical pages are `https://dev.meta.ai/models/muse-glimmer` and the hugging face card above.
  - vendor throughput figures (up to 233 tok/s with speculation on a 5090) describe cards this lab does not have. the only local rows that count here are measured under `runs/` on rocm-aibox.

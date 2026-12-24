# Open-weight text, code, vision, embedding and translation models for an offline AI Store (state as of 24 Dec 2026)

Method note: the newest-model picture was checked directly against the Hugging Face Hub API (`huggingface.co/api/models?author=...&sort=createdAt`, with `gated` and `createdAt` fields). That makes the repo IDs, release dates and gating flags below reliable. It also brought up many 2026 releases that came out after this researcher's training data ends (Qwen3.6, Qwen3.8, Qwen4, Gemma 4, Granite 4.2, LFM3, Hy-MT3, PaddleOCR-VL-1.8, embeddinggemma-2, Molmo3 and others). Some licences, sizes and benchmark claims could only be checked on a few model cards. Anything not checked this session is marked **[UNVERIFIED]**.

VRAM/RAM figures marked "est." use this rule: Q4_K_M ≈ 0.6 GB per billion parameters for the weights, plus 1–2 GB for the KV cache at 8K context. Figures marked "Ollama" are the measured download sizes from the Ollama library, as reported by locul.ai on 15 Dec 2026.

Tier definitions (from the brief): **Eco** = CPU only or ≤4 GB VRAM with 8–16 GB RAM. **Balanced** = 6–8 GB VRAM. **High** = 12–16 GB VRAM. **Max** = 24 GB+ VRAM, multi-GPU, or 64 GB+ unified memory.

---

## Which model families lead each niche as of late 2026, and what is newest?

### Takeaway
Qwen and Gemma 4 lead the consumer-PC niches in Dec 2026. Qwen3.5 Small (0.8B/2B/4B/9B, Feb–Mar 2026) is still Qwen's newest small line. Qwen3.6 (Apr 2026), Qwen3.8-27B (Aug 2026) and Qwen4-35B-A3B (3 Dec 2026) cover the 24 GB+ tiers. Gemma 4 (E2B/E4B/12B/26B-A4B/31B, Mar–May 2026) moved to Apache 2.0 and is **not gated**, unlike Gemma 3. Meta has released no new open Llama weights since Llama 4 (Apr 2025), and every meta-llama repo is gated. Strong permissive alternatives are IBM Granite 4.2 (Aug 2026), Mistral Ministral 3 (Dec 2025), gpt-oss-20b, and LiquidAI LFM3 for very small devices.

### Cited Findings

**Qwen (Alibaba), all repos ungated**
- The Hub API shows this release timeline: Qwen3.5-397B-A17B (16 Feb 2026); Qwen3.5-27B, Qwen3.5-35B-A3B and Qwen3.5-122B-A10B (24 Feb 2026); Qwen3.5-9B and Qwen3.5-4B (27 Feb 2026); Qwen3.5-2B and Qwen3.5-0.8B (28 Feb 2026); Qwen3.6-35B-A3B (15 Apr 2026); Qwen3.6-27B (21 Apr 2026); Qwen3.8-27B (5 Aug 2026); Qwen3.8-Flash-Next (24 Aug 2026); Qwen4-35B-A3B and its FP8 variant (3 Dec 2026). There is no Qwen3.6 or Qwen3.8 model below 27B, so Qwen3.5 remains the newest small Qwen line. — [HF API: Qwen models by createdAt](https://huggingface.co/api/models?author=Qwen&sort=createdAt&direction=-1&limit=60)
- The four Qwen3.5 Small models are open-weight under Apache 2.0. Qwen3.5 Medium covers 35B-A3B, 27B, 122B-A10B and 397B-A17B. The Hub lists the 9B as about 10B and the 4B as about 5B, because the counts include the vision encoder. — [NYU Shanghai RITS summary](https://rits.shanghai.nyu.edu/ai/qwen-3-5-small-models-9b-parameters-that-beat-120b/); [Qwen/Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)
- All Qwen3.5 and later models carry the pipeline tag `image-text-to-text`, which means they are natively vision-language models. — [HF API search Qwen3](https://huggingface.co/api/models?search=Qwen3&author=Qwen&sort=downloads&direction=-1&limit=60)
- Qwen3.5-9B has a native context length of 262,144 tokens. — [Qwen/Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)
- **Qwen3.8-27B** model card:
  - 27B dense with a vision encoder (28B on the Hub). Takes images and video.
  - 262K native context, extendable to 1M with YaRN. Apache-2.0.
  - Thinking mode is on by default, with `reasoning_effort` set to xhigh, medium or low.
  - Runtimes: Transformers, vLLM, SGLang, llama.cpp, Ollama, LM Studio.
  - Vendor-reported coding scores: SWE-bench Pro 61.7, Terminal Bench 2.1 73.0, LiveCodeBench v6 90.3.
  - No smaller Qwen3.8 sizes are mentioned.
  - [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B)
- **Qwen4-35B-A3B** model card:
  - 35B total, 3B active parameters, plus about 20B of n-gram embeddings and 2B of MTP parameters (57B params on the Hub in BF16).
  - Takes image and video input. About 1M-token native context. Apache-2.0.
  - Thinking `reasoning_effort` levels: high (default), xhigh, low and off.
  - Runtimes: llama.cpp, Ollama, Unsloth, LiteRT-LM, MLX (via mlx-vlm), vLLM and SGLang.
  - Says that more Qwen4 open models are "on its way" but gives no sizes or dates.
  - [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- Qwen4-Max is API-only (16 Nov 2026). Qwen4-27B and other sizes have been announced but have no weights yet. — [runelab.ai](https://runelab.ai/en/blog/post/what-is-qwen4); [felloai](https://felloai.com/qwen-4/) (secondary sources; the release date of the open 35B-A3B weights is reported as 3 or 4 Dec 2026, and the HF API createdAt is 2026-12-03)

**Gemma 4 (Google), not gated**
- Repo creation dates: google/gemma-4-E2B-it and gemma-4-E4B-it (2 Mar 2026), gemma-4-31B-it and gemma-4-26B-A4B-it (11 Mar 2026), gemma-4-12B-it (23 May 2026). All Gemma 4 repos have `gated: false`. Gemma 3 and Gemma 3n repos are still `gated: manual`. — [HF API google gemma-4](https://huggingface.co/api/models?author=google&search=gemma-4&sort=downloads&direction=-1&limit=30)
- Google ships official QAT Q4_0 GGUFs: `google/gemma-4-{E2B,E4B,12B,26B-A4B,31B}-it-qat-q4_0-gguf`. Unsloth also publishes QAT GGUFs (`unsloth/gemma-4-*-it-qat-GGUF`). — [HF API google](https://huggingface.co/api/models?author=google&sort=createdAt&direction=-1&limit=50); [HF API unsloth](https://huggingface.co/api/models?author=unsloth&search=GGUF&sort=createdAt&direction=-1&limit=80)
- Gemma 4 is released under the commercially permissive Apache 2.0 licence. — [Google blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/); [eWeek](https://www.eweek.com/news/google-gemma-4-apache-2-open-models/)
- The gemma-4-E4B-it card lists Apache 2.0 but links to a "Gemma 4 license" document. It describes the model as about 4.5B effective parameters (8B including per-layer embeddings), with text, image and audio input (audio up to 30 s) and video as frames. Context is 128K. Thinking is off by default and toggled with `<|think|>`. — [google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it)
- The 12B "Unified" model was added after launch. Sources list five sizes: E2B, E4B, 12B, 26B A4B and 31B. Context goes up to 256K on the larger models. — [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)

**Other families**
- **Mistral** (all repos ungated):
  - Ministral-3 3B, 8B and 14B, in Instruct and Reasoning variants, with official GGUFs such as `mistralai/Ministral-3-8B-Instruct-2512-GGUF` (Dec 2025).
  - Devstral-Small-2-24B-Instruct-2512.
  - Mistral-Small-4-119B-2603 (Jan 2026), which is 119B and therefore not a small model.
  - Nothing new below 24B in 2026. Mistral-Multimodal-Embed-1B (Nov 2026) is the only new small Mistral model.
  - [HF API mistralai](https://huggingface.co/api/models?author=mistralai&sort=createdAt&direction=-1&limit=40)
- **OpenAI** gpt-oss: still only gpt-oss-20b and gpt-oss-120b (Aug 2025) plus the safeguard variants. All ungated. — [HF API openai](https://huggingface.co/api/models?search=gpt-oss&author=openai)
- **IBM Granite 4.2** (released 25 Aug 2026):
  - Sizes 3B, 8B and 30B, with official GGUFs (`ibm-granite/granite-4.2-{3b,8b,30b}-GGUF`) and MLX builds.
  - The 8B is a dense transformer (not hybrid Mamba), Apache 2.0, with 128K context extendable to 512K.
  - 8B scores: SWE-Bench Verified 47.67, MMLU-Pro 74.04, BFCL v4 52.39.
  - All IBM repos are ungated.
  - [ibm-granite/granite-4.2-8b](https://huggingface.co/ibm-granite/granite-4.2-8b); [HF API ibm-granite](https://huggingface.co/api/models?author=ibm-granite&sort=createdAt&direction=-1&limit=40)
- **LiquidAI LFM3** (Oct 2026):
  - LFM3-1.7B (1.73B, 256K context, LFM Open License v1.0) is aimed at local agents, tool calling and structured output. The card warns it is not suited to agentic coding or complex multi-step reasoning.
  - Shipped as GGUF, MLX and ONNX. Variants include LFM3-VL-2B, LFM3-Audio-2B and LFM3-Omni-2B.
  - The card does not state commercial terms. **[UNVERIFIED: earlier LFM licences restricted commercial use above a revenue threshold. Check the LFM Open License v1.0 text.]**
  - [LiquidAI/LFM3-1.7B](https://huggingface.co/LiquidAI/LFM3-1.7B); [HF API LiquidAI](https://huggingface.co/api/models?author=LiquidAI&sort=createdAt&direction=-1&limit=30)
- **Hugging Face SmolLM**: no new SmolLM or SmolVLM release after SmolLM3-3B (Jul 2025) and SmolVLM2 (Feb 2025). All ungated. — [HF API HuggingFaceTB](https://huggingface.co/api/models?author=HuggingFaceTB&sort=createdAt&direction=-1&limit=30)
- **Microsoft**: no new general-purpose Phi LLM in 2026. The latest-created repos are specialised (Fara1.5 computer-use agents, Sico-GUI, Aion-1.0-Instruct-2.3B from Nov 2026, Mage-VL). Phi-4-mini (3.8B, 2.5 GB in Ollama) is still in the Ollama library. — [HF API microsoft](https://huggingface.co/api/models?author=microsoft&sort=createdAt&direction=-1&limit=60); [locul.ai](https://locul.ai/blog/best-local-llm)
- **AllenAI** (Molmo and OLMo):
  - Molmo3-4B (24 Nov 2026) and Molmo3-8B (2 Dec 2026) VLMs, plus MolmoWeb2 (2B/4B/9B/27B).
  - Olmo-Research-Preview-72B-A4B-Base (15 Dec 2026, `gated: manual`) is the only gated AllenAI repo seen.
  - No new instruct OLMo below 72B appeared in the 40 most recent repos.
  - [HF API allenai](https://huggingface.co/api/models?author=allenai&sort=createdAt&direction=-1&limit=40)
- **Z.ai GLM**: GLM-4.7-Flash (19 Jan 2026), GLM-OCR (30 Jan 2026) and GLM-5.3-Flash (Aug 2026, image-text-to-text). GLM-5.x and 5.4 are frontier-size and cloud-scale. All ungated. — [HF API zai-org](https://huggingface.co/api/models?author=zai-org&sort=createdAt&direction=-1&limit=30)
- **DeepSeek**: only frontier MoEs (V4-Flash/Pro, V4.1-Flash) plus DeepSeek-OCR-2 (27 Jan 2026). No new small distills in 2026. All ungated. — [HF API deepseek-ai](https://huggingface.co/api/models?author=deepseek-ai&sort=createdAt&direction=-1&limit=25)
- **NVIDIA**: Nemotron 3.5 family (Oct–Nov 2026), including NVIDIA-Nemotron-3.5-Bolt-E2B/E4B (small), Nemotron-3.5-Lightning-30B-A3B, Nemotron-3.5-Rerank-1B/8B, Nemotron-3.5-Embed-8B and Nemotron-Labs-Dory2.0-4B (GGUF, 22 Dec 2026). All ungated. — [HF API nvidia Nemotron](https://huggingface.co/api/models?author=nvidia&search=Nemotron&sort=createdAt&direction=-1&limit=40)
- **Meta**: every meta-llama repo is `gated: manual`, and the newest is Llama-4 / Llama-Guard-4 (Apr 2025). — [HF API meta-llama](https://huggingface.co/api/models?author=meta-llama&sort=createdAt&direction=-1&limit=15)
- **Community tier picks (15 Dec 2026)**:
  - 8 GB RAM: qwen3.5:4b (4.0 GB), with nemotron-3-nano:4b (2.9 GB) as runner-up.
  - 8 GB VRAM: lfm2.5:8b (5.2 GB, 8B-A1B).
  - 16 GB laptop: qwen3.5:9b (7.6 GB), with gemma4:12b (8.0 GB) as runner-up.
  - 16–20 GB VRAM: gpt-oss:20b (14 GB).
  - 24 GB VRAM or 32 GB Mac: gemma4:26b (19 GB), with qwen3.6:27b (19 GB) as runner-up.
  - 32 GB VRAM: qwen3.6:35b (23 GB).
  - 64 GB Mac: qwen4:35b-a3b (37 GB).
  - 96 GB+: gpt-oss:120b (65 GB) and qwen3.5:122b (81 GB).
  - [locul.ai, updated 15 Dec 2026](https://locul.ai/blog/best-local-llm)
- Community roundups name Gemma 4 the best all-rounder and writing favourite, and Qwen3.6-27B the 24 GB default (as of mid-2026). — [bigguyonstuff r/LocalLLaMA synthesis](https://bigguyonstuff.com/best-local-llm-2026-megathread-synthesis/); [benchlm.ai](https://benchlm.ai/best/local-llm)

### Inferences — the proposed catalogue (general chat and reasoning, 20 entries)
The VRAM column follows the method note above: "Ollama" means the measured download size, "est." means the rule-of-thumb estimate. The recommended runtime for all of these is llama.cpp or Ollama (GGUF), plus MLX on Apple Silicon. vLLM is only relevant for the Max tier.

| # | Model (HF repo) | GGUF repo | Params | Best at | Licence / commercial | Q4 VRAM/RAM | Tier |
|---|---|---|---|---|---|---|---|
| 1 | Qwen/Qwen3.5-0.8B | unsloth/Qwen3.5-0.8B-MTP-GGUF (plain unsloth/Qwen3.5-0.8B-GGUF **[UNVERIFIED]**) | 0.8B (+vision) | Phones/old PCs, classification, routing | Apache-2.0 / yes | ~1 GB est. | Eco |
| 2 | Qwen/Qwen3.5-2B | unsloth/Qwen3.5-2B-MTP-GGUF | 2B | Fast CPU chat, simple tools | Apache-2.0 / yes | ~2 GB est. | Eco |
| 3 | Qwen/Qwen3.5-4B | unsloth/Qwen3.5-4B-MTP-GGUF | 4B (5B incl. ViT) | Best 8 GB-RAM all-rounder (text and image) | Apache-2.0 / yes | 4.0 GB (Ollama) | Eco / Balanced |
| 4 | Qwen/Qwen3.5-9B | unsloth/Qwen3.5-9B-MTP-GGUF | 9B (10B) | Best 16 GB laptop pick; thinking, tools, vision | Apache-2.0 / yes | 7.6 GB (Ollama) | Balanced (tight) / High |
| 5 | google/gemma-4-E2B-it | google/gemma-4-E2B-it-qat-q4_0-gguf | ~2B effective | On-device multimodal (text, image, audio) | Apache-2.0 (links "Gemma 4 license") / yes | ~2–3 GB est. | Eco |
| 6 | google/gemma-4-E4B-it | google/gemma-4-E4B-it-qat-q4_0-gguf | ~4.5B effective / 8B total | Small multilingual chat, audio and vision | Apache-2.0 / yes | ~4–5 GB est. | Eco / Balanced |
| 7 | google/gemma-4-12B-it | google/gemma-4-12B-it-qat-q4_0-gguf | 12B | Writing and general chat; multimodal | Apache-2.0 / yes | 8.0 GB (Ollama) | High (Balanced with offload) |
| 8 | google/gemma-4-26B-A4B-it | google/gemma-4-26B-A4B-it-qat-q4_0-gguf | 26B MoE, 4B active | Best 24 GB all-rounder; fast MoE | Apache-2.0 / yes | 19 GB (Ollama) | Max (High with CPU-offload MoE) |
| 9 | google/gemma-4-31B-it | google/gemma-4-31B-it-qat-q4_0-gguf | 31B dense | Highest-quality Gemma | Apache-2.0 / yes | ~20 GB est. | Max |
| 10 | Qwen/Qwen3.6-27B | bartowski or unsloth Qwen3.6-27B-GGUF **[repo name UNVERIFIED]** | 27B dense | 24 GB general/coding default (mid-2026) | Apache-2.0 assumed **[UNVERIFIED]** | 19 GB (Ollama) | Max |
| 11 | Qwen/Qwen3.8-27B | unsloth/Qwen3.8-27B-GGUF | 27B dense + ViT | Strongest dense 27B; agentic coding and reasoning | Apache-2.0 / yes | ~17–19 GB est. | Max |
| 12 | Qwen/Qwen3.6-35B-A3B | (Qwen3.6 GGUF repo **[UNVERIFIED]**) | 35B MoE, 3B active | Fast agentic coding MoE | Apache-2.0 assumed **[UNVERIFIED]** | 23 GB (Ollama) | Max (High with MoE offload + 32 GB RAM) |
| 13 | Qwen/Qwen4-35B-A3B | unsloth/Qwen4-35B-A3B-GGUF; bartowski/Qwen4-35B-A3B-GGUF | 35B/3B active (+20B n-gram embeddings) | Newest flagship (Dec 2026); 1M context | Apache-2.0 / yes | 37 GB (Ollama) | Max (48 GB+ VRAM / 64 GB Mac) |
| 14 | openai/gpt-oss-20b | ggml-org or unsloth gpt-oss-20b-GGUF **[UNVERIFIED name]** | 21B MoE | Reasoning and tool use on 16 GB cards | Apache-2.0 / yes | 14 GB (Ollama) | High |
| 15 | openai/gpt-oss-120b | (as above) | 117B MoE | Max-tier reasoning | Apache-2.0 / yes | 65 GB (Ollama) | Max (96 GB+) |
| 16 | mistralai/Ministral-3-8B-Instruct-2512 | mistralai/Ministral-3-8B-Instruct-2512-GGUF | 8B | European languages; vision; permissive | Apache-2.0 **[UNVERIFIED this session]** | ~5.5 GB est. | Balanced |
| 17 | mistralai/Ministral-3-14B-Reasoning-2512 | mistralai/Ministral-3-14B-Reasoning-2512-GGUF | 14B | Reasoning mid-size | Apache-2.0 **[UNVERIFIED]** | ~9 GB est. | High |
| 18 | ibm-granite/granite-4.2-8b | ibm-granite/granite-4.2-8b-GGUF | 8B | Enterprise-safe tools and RAG, 512K context | Apache-2.0 / yes | ~5.5 GB est. | Balanced |
| 19 | ibm-granite/granite-4.2-3b | ibm-granite/granite-4.2-3b-GGUF | 3B | Low-end enterprise assistant | Apache-2.0 / yes (family licence) | ~2.5 GB est. | Eco |
| 20 | LiquidAI/LFM3-1.7B | LiquidAI/LFM3-1.7B-GGUF **[UNVERIFIED name; DSpark/DFlash2 GGUFs confirmed]** | 1.73B | CPU-fast agents, JSON and tool calls | LFM Open License v1.0 / conditional **[UNVERIFIED]** | ~1.2 GB est. | Eco |

Optional extras:
- LiquidAI LFM2.5-8B-A1B: unsloth/LFM2.5-8B-A1B-GGUF, 5.2 GB, Balanced.
- HuggingFaceTB/SmolLM3-3B: fully open data, Apache-2.0 **[licence from memory]**.
- microsoft Phi-4-mini-instruct: 3.8B, MIT **[from memory]**.
- zai-org/GLM-4.7-Flash: 30B-A3B MoE, MIT **[size and licence from memory, UNVERIFIED]**.
- NVIDIA-Nemotron-3.5-Bolt-E4B (unsloth GGUF exists): NVIDIA Open Model License **[UNVERIFIED]**.

### Gaps
- Licences for Qwen3.6 were not verified on the model card. Qwen3.5 and Qwen3.8/Qwen4 are Apache-2.0.
- The exact name of a plain (non-MTP) unsloth Qwen3.5 GGUF repo was not confirmed. The confirmed names carry an `-MTP-GGUF` suffix (13–15 May 2026). The MTP builds need a llama.cpp version with MTP support **[UNVERIFIED]**.
- The Gemma 4 "Apache 2.0 vs Gemma 4 license" link ambiguity on the HF card was not resolved. Google's blog says Apache 2.0.
- No independent (non-vendor) benchmark ranking all Dec 2026 small models was found. LMArena and Artificial Analysis were not fetched.

---

## Which are the best small coding models (completion and agentic) per tier?

### Takeaway
The agentic-coding leaders by tier are:
- **High (16 GB):** Devstral-Small-2-24B, or gpt-oss-20b.
- **Max (24 GB):** Qwen3.8-27B and Qwen3.6-27B, or Qwen3-Coder-30B-A3B for speed.
- **64 GB+:** Qwen3-Coder-Next or Qwen4-35B-A3B.
- **Below 12 GB:** Qwen3.5-9B and Granite 4.2-8B, which are best for single-file help.

For IDE inline (FIM) autocomplete, use a small, fast FIM model; the 1.5B Qwen2.5-Coder is still commonly recommended.

### Cited Findings
- Coding picks by memory (15 Dec 2026):
  - 20–24 GB: devstral-small-2:24b (15 GB, Apache 2.0, 384K context, multi-file and agent use).
  - 24 GB+: qwen3-coder:30b (19 GB, 3.3B active).
  - 32 GB+: qwen3.6:35b (23 GB, agentic).
  - 64 GB: qwen4:35b-a3b (37 GB).
  - 16 GB: qwen3.5:9b (7.6 GB), single-file help.
  - 16 GB card: gpt-oss:20b (14 GB).
  - 8 GB: qwen3.5:4b, autocomplete and snippets only.
  - [locul.ai](https://locul.ai/blog/best-local-llm)
- Qwen3.6-27B is named the top pick for 24 GB GPUs and 32 GB Macs, with a reported 77.2 on SWE-bench Verified. Qwen3-Coder-Next is the 64 GB+ pick (model card: SWE-bench Verified 70.6; 52 GB download). Devstral Small 2 is the 16 GB pick (68.0% from its model card). For autocomplete, continue.dev officially recommends Qwen2.5-Coder 1.5B. — [search synthesis of codurvy / bestfreewebresources / kilo.ai](https://blog.kilo.ai/p/the-best-local-coding-models-for); [bestfreewebresources](https://www.bestfreewebresources.com/best-local-llm-for-coding-2026) (SEO-grade sources; the numbers are vendor-reported)
- Qwen3.8-27B (vendor-reported): SWE-bench Pro 61.7, Terminal Bench 2.1 73.0, LiveCodeBench v6 90.3. — [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B)
- Qwen4-35B-A3B lists Deep SWE 61.8 and Terminal Bench 4.1 21.2. The card says it is stronger at frontend, 3D and game-dev coding. — [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- Qwen3-Coder repos: Qwen/Qwen3-Coder-30B-A3B-Instruct (Jul 2025) and Qwen/Qwen3-Coder-Next (30 Jan 2026), both ungated. — [HF API search Qwen3](https://huggingface.co/api/models?search=Qwen3&author=Qwen&sort=downloads&direction=-1&limit=60)
- Granite 4.2-8B: SWE-Bench Verified 47.67, LiveCodeBench v6 73.24, Apache 2.0. — [ibm-granite/granite-4.2-8b](https://huggingface.co/ibm-granite/granite-4.2-8b)
- A JetBrains-style "Mellum2.1-12B-A2.5B-Instruct" GGUF exists (bartowski, 25 Nov 2026). Its provenance and licence were not checked. — [HF API bartowski](https://huggingface.co/api/models?author=bartowski&sort=createdAt&direction=-1&limit=80)

### Inferences — coding catalogue entries (8)

| # | Model (HF repo) | GGUF | Params | Best at | Licence | Q4 VRAM | Tier |
|---|---|---|---|---|---|---|---|
| 21 | Qwen/Qwen2.5-Coder-1.5B (base, FIM) | Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF **[from memory]** | 1.5B | Inline tab-autocomplete (FIM) | Apache-2.0 **[from memory]** | ~1.2 GB est. | Eco |
| 22 | Qwen/Qwen3.5-9B (reuse #4) | — | 9B | Single-file coding help | Apache-2.0 | 7.6 GB | Balanced / High |
| 23 | ibm-granite/granite-4.2-8b (reuse #18) | — | 8B | Permissive code and tool-calling assistant | Apache-2.0 | ~5.5 GB | Balanced |
| 24 | mistralai/Devstral-Small-2-24B-Instruct-2512 | unsloth or bartowski Devstral-Small-2 GGUF **[UNVERIFIED]** | 24B | Agentic multi-file coding (Cline/OpenHands-style), 384K context | Apache-2.0 / yes | 15 GB (Ollama) | High (16 GB, tight) / Max |
| 25 | Qwen/Qwen3-Coder-30B-A3B-Instruct | unsloth Qwen3-Coder-30B-A3B-Instruct-GGUF **[from memory]** | 30B MoE / 3.3B active | Fast agentic coding; runs with CPU offload | Apache-2.0 / yes | 19 GB (Ollama) | Max (High with offload) |
| 26 | Qwen/Qwen3.8-27B (reuse #11) | unsloth/Qwen3.8-27B-GGUF | 27B | Best single-24 GB-GPU coding agent | Apache-2.0 | ~17–19 GB | Max |
| 27 | Qwen/Qwen3-Coder-Next | (unsloth GGUF **[UNVERIFIED]**) | ~80B MoE / 3B active **[size from memory]** | Repo-scale agentic coding | Apache-2.0 **[UNVERIFIED]** | ~52 GB download | Max (64 GB+) |
| 28 | Qwen/Qwen4-35B-A3B (reuse #13) | unsloth/Qwen4-35B-A3B-GGUF | 35B/3B active | Frontend, game and 3D code; long context | Apache-2.0 | 37 GB | Max |

### Gaps
- No primary (non-vendor) SWE-bench comparison of Qwen3.8-27B vs Qwen3.6-27B vs Devstral-Small-2 was found.
- A "Qwen4-27B-A3B-Coder" GGUF on bartowski is a community fine-tune (ManniX-ITA), not an official release. There is no official Qwen4 coder yet.
- No 2026 FIM-specific small model was verified. Qwen2.5-Coder still appears in guides, which suggests it is unreplaced but dated.

---

## Which are the best small vision-language and OCR/document models?

### Takeaway
For general image understanding, use the natively multimodal Qwen3.5 (2B/4B/9B) or Gemma 4 (E2B/E4B/12B). There is no separate VLM download needed. For OCR and document parsing, PaddleOCR-VL (0.9B, Apache 2.0, official GGUF; v1.8 released Aug 2026) is the consensus accuracy leader at small size. Alternatives:
- IBM granite-docling-v2 (Nov 2026) for document conversion.
- DeepSeek-OCR-2 for speed and long documents.
- olmOCR-2-7B for English batch PDFs.
- GLM-OCR (Jan 2026).

Florence-2 and SmolVLM2 are now legacy, Eco-tier fallbacks.

### Cited Findings
- PaddleOCR-VL repos: PaddleOCR-VL (Oct 2025), -1.5 (Jan 2026), -1.6 (May 2026), -1.8 (31 Aug 2026), each with an official `-GGUF` sibling. All ungated. — [HF API PaddlePaddle](https://huggingface.co/api/models?author=PaddlePaddle&search=PaddleOCR-VL&sort=createdAt&direction=-1&limit=15)
- PaddleOCR-VL-1.6 is "the best local model for most document pipelines". It is a 0.9B model under Apache 2.0, with OmniDocBench v1.6 overall 96.33. olmOCR 2 is better for English batch archives (82.4 olmOCR-Bench, 7–8B, about 12 GB VRAM). DeepSeek-OCR 2 is the speed/long-document option (about 90.25–91.09 OmniDocBench, with figures differing by benchmark version). — [vdf.ai best local OCR](https://vdf.ai/blog/best-local-ocr-models/); [PaddleOCR-VL-1.6 paper](https://arxiv.org/pdf/2606.03264); [olmOCR 2 paper](https://arxiv.org/pdf/2510.19817)
- DeepSeek-OCR performs poorly on vertical Japanese text, where PaddleOCR-VL holds up better. — [arXiv 2511.15059](https://arxiv.org/pdf/2511.15059)
- deepseek-ai/DeepSeek-OCR-2 was created 27 Jan 2026 and is ungated. zai-org/GLM-OCR was created 30 Jan 2026 and is ungated. — [HF API deepseek-ai](https://huggingface.co/api/models?author=deepseek-ai&sort=createdAt&direction=-1&limit=25); [HF API zai-org](https://huggingface.co/api/models?author=zai-org&sort=createdAt&direction=-1&limit=30)
- The olmOCR-2-7B-1025 model is referenced by many community GGUF and FP8 conversions (for example 42ailab/olmOCR-2-7B-1025-GGUF and cstr/olmOCR-2-7B-1025-GGUF). — [HF API olmOCR search](https://huggingface.co/api/models?search=olmOCR&sort=createdAt&direction=-1&limit=15)
- IBM repos: granite-docling-v2-2b (23 Nov 2026), plus 500M and 2B MLX builds; granite-vision-5.0-4b (14 Oct 2026, official GGUF); granite-embedding-748m-vision-r2 (visual document retrieval). All ungated. — [HF API ibm-granite](https://huggingface.co/api/models?author=ibm-granite&sort=createdAt&direction=-1&limit=40)
- AllenAI Molmo3-4B (24 Nov 2026) and Molmo3-8B (2 Dec 2026), image-text-to-text, ungated. — [HF API allenai](https://huggingface.co/api/models?author=allenai&sort=createdAt&direction=-1&limit=40)
- Qwen3-VL-2B, 4B and 8B-Instruct come with official Qwen GGUF repos (`Qwen/Qwen3-VL-{2B,4B,8B}-Instruct-GGUF`, Oct 2025). They are now superseded for general use by the natively multimodal Qwen3.5. — [HF API search Qwen3](https://huggingface.co/api/models?search=Qwen3&author=Qwen&sort=downloads&direction=-1&limit=60)
- SmolVLM2 256M, 500M and 2.2B (Feb 2025) have had no update since then. — [HF API HuggingFaceTB](https://huggingface.co/api/models?author=HuggingFaceTB&sort=createdAt&direction=-1&limit=30)
- LiquidAI LFM3-VL-2B (Oct–Dec 2026) is available as GGUF and MLX. — [HF API LiquidAI](https://huggingface.co/api/models?author=LiquidAI&sort=createdAt&direction=-1&limit=30)

### Inferences — vision/OCR catalogue entries (8)
Runtime notes:
- PaddleOCR-VL, Qwen3.5, Gemma 4, Granite-vision and LFM3-VL have GGUF builds for llama.cpp (multimodal projector).
- olmOCR, DeepSeek-OCR-2 and granite-docling are best run through transformers or vLLM (docling for granite-docling).
- Florence-2 runs through transformers or ONNX.

| # | Model (HF repo) | GGUF | Params | Best at | Licence | VRAM | Tier |
|---|---|---|---|---|---|---|---|
| 29 | PaddlePaddle/PaddleOCR-VL-1.8 | PaddlePaddle/PaddleOCR-VL-1.8-GGUF | ~0.9B | Best-accuracy document parsing (tables, formulas, multilingual) | Apache-2.0 (per v1.6 review) / yes | ~2 GB est. | Eco |
| 30 | ibm-granite/granite-docling-v2-2b | MLX only confirmed | 2B | PDF to structured Markdown/DocTags via Docling | Apache-2.0 **[family assumption]** | ~3 GB est. | Eco / Balanced |
| 31 | deepseek-ai/DeepSeek-OCR-2 | community GGUF **[UNVERIFIED]** | ~3B **[from memory]** | Fast, long-document OCR | MIT **[from memory, UNVERIFIED]** | ~6–8 GB (bf16) est. | Balanced |
| 32 | allenai/olmOCR-2-7B-1025 | 42ailab/olmOCR-2-7B-1025-GGUF (community) | 7B (Qwen2.5-VL base) | English PDF batch conversion | Apache-2.0 **[from memory]** | ~12 GB (bf16/FP8); ~6 GB Q4 est. | Balanced / High |
| 33 | zai-org/GLM-OCR | **[UNVERIFIED]** | ~0.9B **[from memory]** | Lightweight OCR | MIT **[UNVERIFIED]** | ~2 GB est. | Eco |
| 34 | ibm-granite/granite-vision-5.0-4b | ibm-granite/granite-vision-5.0-4b-GGUF | 4B | Charts, forms, enterprise doc QA | Apache-2.0 **[family assumption]** | ~3.5 GB est. | Eco / Balanced |
| 35 | allenai/Molmo3-8B (or Molmo3-4B) | none official seen | 8B / 4B | Pointing/grounding, fully open data | **[UNVERIFIED; Molmo2 was Apache-2.0]** | ~6 GB est. | Balanced |
| 36 | microsoft/Florence-2-large / HuggingFaceTB/SmolVLM2-2.2B-Instruct | ONNX / ggml-org GGUF **[from memory]** | 0.77B / 2.2B | Legacy CPU captioning, OCR, detection | MIT / Apache-2.0 **[from memory]** | <2 GB | Eco |

Also, Qwen3.5-4B/9B and Gemma-4-E4B/12B (#3, #4, #6, #7) are the recommended general-purpose VLMs. LFM3-VL-2B is a fast Eco option.

### Gaps
- No head-to-head of PaddleOCR-VL-1.8 vs granite-docling-v2 vs GLM-OCR was found. The 96.33 figure is for v1.6 (from its own paper).
- Licences for DeepSeek-OCR-2, GLM-OCR, Molmo3 and granite-docling-v2 were not checked on their cards.
- Florence-2 was not found among recent Microsoft repos. Treat it as legacy and unmaintained.

---

## Which are the best embedding and reranker models for local RAG?

### Takeaway
Qwen3-Embedding (0.6B/4B/8B) with Qwen3-Reranker (0.6B/4B/8B) is the strongest permissive local RAG stack. Pick by tier: 0.6B for Eco, 4B for Balanced/High, 8B for Max. Other options:
- **Small or very low-RAM devices:** google/embeddinggemma-2 (Sep 2026, ungated, unsloth GGUF).
- **Hybrid dense and sparse retrieval:** BAAI/bge-m3 (MIT).
- **Multimodal (screenshot and PDF-page) retrieval:** Qwen3-VL-Embedding-2B and Qwen3-VL-Reranker-2B (Jan 2026).
- **Small reranker:** NVIDIA Nemotron-3.5-Rerank-1B (Nov 2026).

### Cited Findings
- The Qwen3 Embedding paper reports Qwen3-Embedding-4B and 8B as the best performers, and the 0.6B as trailing only Gemini-Embedding. All three Qwen3-Reranker sizes improve on embedding-only retrieval and beat baseline rerankers. — [Qwen3 Embedding paper (arXiv 2506.05176)](https://arxiv.org/pdf/2506.05176)
- Repos: Qwen/Qwen3-Embedding-0.6B, 4B and 8B; Qwen/Qwen3-Reranker-0.6B and 4B (an 8B also exists per the paper); Qwen/Qwen3-VL-Embedding-2B and Qwen/Qwen3-VL-Reranker-2B (7 Jan 2026). — [HF API search Qwen3](https://huggingface.co/api/models?search=Qwen3&author=Qwen&sort=downloads&direction=-1&limit=60); [Qwen3-VL-Embedding paper](https://arxiv.org/pdf/2601.04720)
- Open-source Qwen3 embedding is reported #1 on RTEB as of 23 Nov 2026. — [maximem.ai](https://www.maximem.ai/blog/best-embedding-models-2026) (blog, secondary)
- Guide consensus:
  - 8B embedding for about 16 GB GPUs, 0.6B for laptops.
  - EmbeddingGemma is the top text-only multilingual model under 500M on MTEB. It has a 2K context and Gemma terms (not Apache) for v1.
  - BGE-M3 (MIT) is the pick for hybrid dense and sparse retrieval.
  - [agentpedia](https://agentpedia.codes/blog/best-embedding-and-reranker-models-for-rag-agents-2026); [bestllmfor](https://bestllmfor.com/best/embeddings-self-hosted/)
- google/embeddinggemma-2 (14 Sep 2026, `gated: false`); unsloth/embeddinggemma-2-GGUF (6 Oct 2026); google/embeddinggemma-biomed (Nov 2026, `gated: auto`). — [HF API google](https://huggingface.co/api/models?author=google&sort=createdAt&direction=-1&limit=50); [HF API unsloth](https://huggingface.co/api/models?author=unsloth&search=GGUF&sort=createdAt&direction=-1&limit=80)
- NVIDIA ships Nemotron-3.5-Rerank-1B (BF16 and NVFP4, Nov 2026), Nemotron-3.5-Rerank-8B and Nemotron-3.5-Embed-8B (visual-document retrieval). Mistral ships Mistral-Multimodal-Embed-1B (Nov 2026). IBM ships granite-embedding-748m-vision-r2. All ungated. — [HF API nvidia](https://huggingface.co/api/models?author=nvidia&search=Nemotron&sort=createdAt&direction=-1&limit=40); [HF API mistralai](https://huggingface.co/api/models?author=mistralai&sort=createdAt&direction=-1&limit=40); [HF API ibm-granite](https://huggingface.co/api/models?author=ibm-granite&sort=createdAt&direction=-1&limit=40)
- Locul's local app uses `nomic-embed-text` for its private-mode search. — [locul.ai](https://locul.ai/blog/best-local-llm)

### Inferences — RAG catalogue entries (7)
Runtimes:
- **Embeddings:** llama.cpp `--embedding` or Ollama, sentence-transformers, or ONNX/fastembed.
- **Rerankers:** transformers or sentence-transformers CrossEncoder (llama.cpp supports reranking for some architectures **[UNVERIFIED for each]**).

| # | Model | GGUF | Params | Best at | Licence | Memory | Tier |
|---|---|---|---|---|---|---|---|
| 37 | Qwen/Qwen3-Embedding-0.6B | Qwen/Qwen3-Embedding-0.6B-GGUF **[from memory]** | 0.6B | Default multilingual RAG embedder | Apache-2.0 **[from memory]** | ~1 GB | Eco |
| 38 | Qwen/Qwen3-Embedding-4B (8B for Max) | Qwen/...-GGUF **[from memory]** | 4B / 8B | Top-accuracy retrieval | Apache-2.0 **[from memory]** | ~3 GB / ~5–6 GB Q4 est. | Balanced / High / Max |
| 39 | Qwen/Qwen3-Reranker-0.6B (4B for High) | community GGUF | 0.6B / 4B | Rerank top-k | Apache-2.0 **[from memory]** | ~1.5 GB / ~8 GB fp16 est. | Eco / High |
| 40 | google/embeddinggemma-2 | unsloth/embeddinggemma-2-GGUF | ~300M-class **[UNVERIFIED]** | Tiny on-device embedder | **[UNVERIFIED: v1 was Gemma terms; check v2]** | <1 GB | Eco |
| 41 | BAAI/bge-m3 | community GGUF | 568M **[from memory]** | Hybrid dense + sparse + multi-vector | MIT | ~1.2 GB | Eco |
| 42 | Qwen/Qwen3-VL-Embedding-2B + Qwen/Qwen3-VL-Reranker-2B | **[UNVERIFIED]** | 2B each | Retrieval over screenshots, PDFs and images | Apache-2.0 **[UNVERIFIED]** | ~4–5 GB fp16 each est. | Balanced |
| 43 | nvidia/Nemotron-3.5-Rerank-1B-BF16 | none seen | 1B | Small, strong reranker | NVIDIA Open Model License **[UNVERIFIED]** | ~2.5 GB | Eco / Balanced |

### Gaps
- Current MTEB and RTEB leaderboard positions were not fetched directly; the ranking claims come from the paper and blogs.
- The embeddinggemma-2 licence and parameter count were not verified.
- jina-reranker and jina-embeddings licences (historically CC-BY-NC for some versions) were not checked. Avoid them for commercial use unless verified.

---

## Which are the best offline translation models, and what are their licences?

### Takeaway
For a commercial-friendly desktop store, Tencent **Hy-MT3** (1.8B/7B/30B-A3B, 17 Nov 2026, official GGUF, ungated) and Google **TranslateGemma** (4B/12B/27B, Jan 2026, 55 languages) are the leading translation LLMs. Note two catches:
- TranslateGemma repos are **gated (manual)**.
- TranslateGemma is built on Gemma 3, so it likely uses Gemma terms rather than Apache **[licence UNVERIFIED]**.

Other options:
- **NLLB-200** (200 languages) is CC-BY-NC-4.0 (non-commercial). Offer it only with a clear non-commercial warning.
- **MADLAD-400** (Apache-2.0 **[from memory]**) is the permissive long-tail-language fallback.
- General LLMs (Qwen3.5/Gemma 4) also translate well for major languages.

### Cited Findings
- Tencent repos: Hy-MT3-1.8B, Hy-MT3-7B and Hy-MT3-30B-A3B, each with official `-GGUF` and `-FP8` variants (17 Nov 2026), plus the earlier Hy-MT2 (May 2026). All `gated: false` with pipeline tag `translation`. Unsloth also publishes Hy-MT2 GGUFs. — [HF API tencent MT](https://huggingface.co/api/models?author=tencent&search=MT&sort=createdAt&direction=-1&limit=20); [HF API unsloth](https://huggingface.co/api/models?author=unsloth&search=GGUF&sort=createdAt&direction=-1&limit=80)
- Google repos: google/translategemma-4b-it, 12b-it and 27b-it (created 12 Jan 2026), all `gated: manual`. Ungated community GGUFs exist (mradermacher/translategemma-{4b,12b,27b}-it-GGUF, bullerwins, mlx-community/translategemma-4b-it-4bit). — [HF API translategemma](https://huggingface.co/api/models?search=translategemma&sort=downloads&direction=-1&limit=15)
- TranslateGemma was released in Jan 2026 and is built on Gemma 3, covering 55 languages. Ollama download sizes are about 3.3 GB (4B), 8.1 GB (12B) and 17 GB (27B). The 27B has the lowest error rate on Google's card (developer-reported). Hy-MT2 and NiuTrans LMT-60 are suggested for Chinese, Asian languages and terminology control. nllb-200-distilled-600M remains a wide-coverage option. Other options: Seed-X-PPO-7B, PLaMo 3 Translate, Index-Translate-9B. — [promptquorum](https://www.promptquorum.com/prompt-bites/best-local-llm-for-translation); [selfhost.directory](https://selfhost.directory/models/translation); [SiliconFlow](https://www.siliconflow.com/articles/best-open-source-models-for-translation) (SEO-grade sources)
- No head-to-head benchmark of TranslateGemma vs Hy-MT vs NLLB on the same language pairs was found. — (same sources)

### Inferences — translation catalogue entries (5)

| # | Model | GGUF | Params | Best at | Licence / commercial | Memory | Runtime | Tier |
|---|---|---|---|---|---|---|---|---|
| 44 | tencent/Hy-MT3-1.8B (7B for Balanced/High) | tencent/Hy-MT3-1.8B-GGUF / tencent/Hy-MT3-7B-GGUF | 1.8B / 7B | 30+ language MT, strong on Chinese and Asian languages | Tencent Hunyuan licence **[UNVERIFIED; earlier Hunyuan licences excluded EU/UK/South Korea, so check]** | ~1.5 GB / ~5 GB est. | llama.cpp | Eco / Balanced |
| 45 | google/translategemma-4b-it (12b-it for High) | mradermacher/translategemma-4b-it-GGUF | 4B / 12B | 55-language high-quality MT | Gemma terms **[UNVERIFIED]**; **gated** | 3.3 GB / 8.1 GB (Ollama) | llama.cpp | Eco / Balanced / High |
| 46 | facebook/nllb-200-distilled-600M (1.3B variant too) | CTranslate2 conversions | 600M | 200 languages, low-resource | **CC-BY-NC-4.0, non-commercial** **[from memory, well-established]** | ~1–2.5 GB | CTranslate2 / transformers | Eco |
| 47 | google/madlad400-3b-mt | CTranslate2 / GGUF **[UNVERIFIED]** | 3B | 400+ languages, permissive | Apache-2.0 **[from memory]** | ~3–6 GB | transformers / CTranslate2 | Eco / Balanced |
| 48 | tencent/Hy-MT3-30B-A3B | tencent/Hy-MT3-30B-A3B-GGUF | 30B / 3B active | Best-quality local MT | as #44 | ~18 GB est. | llama.cpp | Max |

Not recommended for a commercial store: facebook/seamless-m4t-v2-large (speech and text translation, CC-BY-NC-4.0 **[from memory]**). It belongs in the speech-model catalogue if it is included at all.

### Gaps
- The Hy-MT3 licence text and language count were not checked on the card.
- The TranslateGemma licence wording was not checked.
- The MADLAD-400 repo ID and licence are from memory.

---

## Which repos are gated (requiring HF login and accepting terms)?

### Takeaway
Most current leaders are ungated. The gated exceptions confirmed via the HF API are:
- **all meta-llama repos** (manual)
- **Gemma 3 / Gemma 3n** (manual)
- **TranslateGemma** (manual)
- **MedGemma 2 and embeddinggemma-biomed** (auto)
- **allenai/Olmo-Research-Preview-72B-A4B-Base** (manual)

Gemma 4 dropped gating. The store should support HF token login for these, or steer users to ungated community GGUF mirrors where the licence allows redistribution.

### Cited Findings
- meta-llama: all 15 most-recent repos are `gated: manual`. — [HF API meta-llama](https://huggingface.co/api/models?author=meta-llama&sort=createdAt&direction=-1&limit=15)
- Google:
  - All Gemma 4 repos are `gated: false`.
  - gemma-3-4b-it, gemma-3n-E4B-it and gemma-3-12b-it-qat are `gated: manual`.
  - translategemma-4b, 12b and 27b-it are `gated: manual`.
  - medgemma-2-* and embeddinggemma-biomed are `gated: "auto"`.
  - embeddinggemma-2 is `gated: false`.
  - [HF API google gemma-4](https://huggingface.co/api/models?author=google&search=gemma-4&sort=downloads&direction=-1&limit=30); [HF API translategemma](https://huggingface.co/api/models?search=translategemma&sort=downloads&direction=-1&limit=15); [HF API google](https://huggingface.co/api/models?author=google&sort=createdAt&direction=-1&limit=50)
- AllenAI: Olmo-Research-Preview-72B-A4B-Base is `gated: manual`. The other recent repos are ungated. — [HF API allenai](https://huggingface.co/api/models?author=allenai&sort=createdAt&direction=-1&limit=40)
- Ungated (all recent repos checked): Qwen, mistralai, openai (gpt-oss), ibm-granite, LiquidAI, nvidia (Nemotron), zai-org, deepseek-ai, tencent (Hy-MT), PaddlePaddle, HuggingFaceTB. — the HF API pages above for each organisation
- Microsoft: the GELab-Zero-4B-preview-Sico-Evolution repo is `gated: auto`. Other recent repos are ungated. — [HF API microsoft](https://huggingface.co/api/models?author=microsoft&sort=createdAt&direction=-1&limit=60)

### Inferences
- The catalogue above is mostly free of gated models. TranslateGemma is the only gated core entry, and it can be served from ungated community GGUFs (mradermacher/bullerwins). Do this only if the Gemma terms allow redistribution, which they historically did with terms passed through **[UNVERIFIED for TranslateGemma]**.
- Licence buckets for the store's "commercial use" flag:
  - **Commercial use allowed:** Apache-2.0 (Qwen3.5/3.8/4, Gemma 4, gpt-oss, Granite 4.2, Mistral Ministral/Devstral, PaddleOCR-VL) and MIT (bge-m3).
  - **Conditional:** LFM Open License, NVIDIA Open Model License, Tencent Hunyuan licence, Gemma terms (TranslateGemma, EmbeddingGemma v1), Llama community licence.
  - **Non-commercial:** CC-BY-NC (NLLB, Seamless).

### Gaps
- `gated` values were read from the 15–60 most recent repos per organisation. Older repos such as microsoft/Florence-2, BAAI/bge-m3, facebook/nllb-200 and google/madlad400 were not individually checked. NLLB and MADLAD are believed ungated **[UNVERIFIED]**.
- LMArena and Artificial Analysis leaderboards were not fetched. Rankings rely on model cards, the HF API and community or blog syntheses, many of which are SEO-grade and give conflicting version names. For example, one blog names "Qwen3.8-27B" as unverified, but the HF API confirms it exists.

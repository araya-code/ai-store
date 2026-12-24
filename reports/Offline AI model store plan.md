# Build AI Store around recipes, not models

AI Store should be a Windows-first desktop app (Tauri shell, Rust supervisor, Python only where unavoidable) where all ~150 models are **entries in a signed catalog of data**, not individually coded integrations. Those entries run on about **eight shared runtimes**: llama.cpp, stable-diffusion.cpp, whisper.cpp/sherpa-onnx, ONNX Runtime, CTranslate2, and a few uv-managed Python "recipes" for transformers, diffusers and a headless ComfyUI. They appear through about **a dozen reusable UI templates**. The gap is real. No existing app combines a multimodal catalog, a store-style showcase with reviews, hardware-fit verdicts, a declarative (non-script) installer, cross-model pipelines and an MCP endpoint. Pinokio comes closest, but its own README warns that "scripts can run anything" ([Pinokio](https://github.com/pinokiocomputer/pinokio)).

The December 2026 model landscape suits the project. The strongest consumer-PC models are mostly Apache-2.0 or MIT: Qwen3.5/3.8/4, Gemma 4 (now ungated and Apache), Wan 2.2, Z-Image-Turbo, Qwen3-TTS, VoxCPM2 and ACE-Step 1.5. Three groups still need warnings, though. Many of the best-sounding voice and image models are non-commercial (XTTS-v2, F5-TTS, FLUX dev, Qwen-Image-2.1). Tencent models exclude the EU, UK and South Korea. MiniMax models also exclude the US. Linking to Hugging Face instead of rehosting avoids most redistribution duties, but a disclaimer does not cover voice cloning. EU AI Act Article 50 marking duties have applied since 2 August 2026 ([Orrick](https://www.orrick.com/en/Insights/2026/08/EU-AI-Act-Transparency-OBLIGATIONS-for-AI-Generated-Content-Article-50)), so consent gates and watermarking must ship with Voice Studio.

A solo developer can realistically ship an MVP in about four months. It would be Python-free, with about 40 models covering chat, image generation, transcription and preset-voice TTS. Voice cloning, dubbing, ComfyUI-backed video and 3D, the node editor and the natural-language pipeline planner come in later phases.

## The catalog: 157 models on 15 shelves, mostly Apache or MIT

The catalog below draws only on models named in the research notes, grouped into the shelves a user would browse. Several conventions apply to every table:

- **Tier** uses the brief's definitions: **E**co = CPU or ≤4 GB VRAM, **B**alanced = 6–8 GB, **H**igh = 12–16 GB, **M**ax = 24 GB+. It means the lowest tier where the model runs well, usually at a quantized size. A range such as "B–H" means usable at the lower tier with offloading and comfortable at the higher.
- **License flags:**
  - **C** = commercial use of the model and its outputs allowed.
  - **C\*** = conditional: a revenue or user cap, attribution, geographic exclusion or acceptable-use flow-down.
  - **NC** = non-commercial, research-only, or "research use" stated on the model card.
  - **?** = not established.
  - **G** = gated on Hugging Face: the user needs an HF account and must accept terms.
- **Runtime codes:** L = llama.cpp (GGUF), SD = stable-diffusion.cpp, W = whisper.cpp, SO = sherpa-onnx, ORT = ONNX Runtime, CT2 = CTranslate2, Py = uv-managed Python (transformers, diffusers, NeMo or the model's own code), CU = ComfyUI, WG = WanGP.
- **Status:**
  - **V** = the repo ID and license were confirmed in the research against the HF API, the model card or a dated license audit.
  - **P** = partially verified: the repo exists, but the license, size or exact ID was not confirmed.
  - **U** = unverified, from researcher memory or a single secondary source. **Every P and U row must be checked on the live model card before it ships.**

By my count from the runtime notes, roughly 90 of the 157 entries have a native, non-Python path. That is the main reason the MVP can avoid Python entirely.

### General chat, reasoning and vision LLMs (22)

Qwen and Gemma 4 lead the consumer niches. The HF API confirms the Qwen3.5 small line (0.8B–9B, February 2026), Qwen3.8-27B (August 2026) and Qwen4-35B-A3B (3 December 2026), and all Qwen repos are ungated ([HF API: Qwen](https://huggingface.co/api/models?author=Qwen&sort=createdAt&direction=-1&limit=60)). Every Qwen3.5-and-later model is natively vision-language, so the catalog does not need a separate general-purpose VLM. Gemma 4 moved to Apache 2.0, and **all Gemma 4 repos are `gated: false`**, while Gemma 3 is still manually gated ([HF API: Gemma 4](https://huggingface.co/api/models?author=google&search=gemma-4&sort=downloads&direction=-1&limit=30); [Google](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)). Meta has released no open Llama weights since April 2025, and every meta-llama repo is gated ([HF API: meta-llama](https://huggingface.co/api/models?author=meta-llama&sort=createdAt&direction=-1&limit=15)). For that reason the catalog omits Llama entirely.

Measured Ollama download sizes anchor the tiers: qwen3.5:4b is 4.0 GB, qwen3.5:9b 7.6 GB, gemma4:12b 8.0 GB, gpt-oss:20b 14 GB, gemma4:26b 19 GB and qwen4:35b-a3b 37 GB ([locul.ai, 15 Dec 2026](https://locul.ai/blog/best-local-llm)).

| # | Model | HF repo (GGUF source) | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 1 | Qwen3.5-0.8B | `Qwen/Qwen3.5-0.8B` (unsloth `-MTP-GGUF`) | C | E | L | V |
| 2 | Qwen3.5-2B | `Qwen/Qwen3.5-2B` | C | E | L | V |
| 3 | Qwen3.5-4B (best 8 GB-RAM all-rounder) | `Qwen/Qwen3.5-4B` | C | E–B | L | V |
| 4 | Qwen3.5-9B (best 16 GB laptop pick) | `Qwen/Qwen3.5-9B` | C | B–H | L | V |
| 5 | Gemma 4 E2B (text, image, audio) | `google/gemma-4-E2B-it` (`-qat-q4_0-gguf`) | C | E | L | V |
| 6 | Gemma 4 E4B | `google/gemma-4-E4B-it` | C | E–B | L | V |
| 7 | Gemma 4 12B (writing favourite) | `google/gemma-4-12B-it` | C | B–H | L | V |
| 8 | Gemma 4 26B-A4B (best 24 GB all-rounder) | `google/gemma-4-26B-A4B-it` | C | H–M | L | V |
| 9 | Gemma 4 31B | `google/gemma-4-31B-it` | C | M | L | V |
| 10 | Qwen3.6-27B | `Qwen/Qwen3.6-27B` | C (assumed) | M | L | P |
| 11 | Qwen3.8-27B (strongest dense 27B) | `Qwen/Qwen3.8-27B` (`unsloth/Qwen3.8-27B-GGUF`) | C | M | L | V |
| 12 | Qwen3.6-35B-A3B | `Qwen/Qwen3.6-35B-A3B` | C (assumed) | H–M | L | P |
| 13 | Qwen4-35B-A3B (1M context) | `Qwen/Qwen4-35B-A3B` (`unsloth/Qwen4-35B-A3B-GGUF`) | C | M (48 GB+) | L | V |
| 14 | gpt-oss-20b | `openai/gpt-oss-20b` | C | H | L | V |
| 15 | gpt-oss-120b | `openai/gpt-oss-120b` | C | M (96 GB+) | L | V |
| 16 | Ministral 3 8B | `mistralai/Ministral-3-8B-Instruct-2512` (+ official `-GGUF`) | C? | B | L | P |
| 17 | Ministral 3 14B Reasoning | `mistralai/Ministral-3-14B-Reasoning-2512` | C? | H | L | P |
| 18 | Granite 4.2 3B | `ibm-granite/granite-4.2-3b` (+ `-GGUF`) | C | E | L | V |
| 19 | Granite 4.2 8B (512K context, tool calls) | `ibm-granite/granite-4.2-8b` (+ `-GGUF`) | C | B | L | V |
| 20 | LFM3 1.7B (CPU agents, JSON) | `LiquidAI/LFM3-1.7B` | C\* (LFM Open License) | E | L | P |
| 21 | LFM2.5 8B-A1B | `unsloth/LFM2.5-8B-A1B-GGUF` | C\*? | B | L | U |
| 22 | SmolLM3 3B (fully open data) | `HuggingFaceTB/SmolLM3-3B` | C (memory) | E | L | P |

### Coding assistants (4 new, plus reuse of #4, #11, #13, #14, #19)

The coding picks by memory are:

- **16 GB card:** gpt-oss-20b, or Devstral Small 2 24B (15 GB, Apache 2.0, 384K context), which is tight.
- **24 GB:** Qwen3-Coder-30B-A3B (19 GB) for speed, or Qwen3.8-27B.
- **64 GB+:** Qwen3-Coder-Next or Qwen4-35B-A3B.
- **8 GB:** Qwen3.5-4B, which handles autocomplete and snippets only.

([locul.ai](https://locul.ai/blog/best-local-llm)). Qwen3.8-27B reports SWE-bench Pro 61.7 and LiveCodeBench v6 90.3. Both are vendor numbers ([Qwen3.8-27B card](https://huggingface.co/Qwen/Qwen3.8-27B)). For inline fill-in-the-middle (FIM) completion, continue.dev still recommends Qwen2.5-Coder 1.5B, which suggests no 2026 small FIM model has replaced it ([kilo.ai](https://blog.kilo.ai/p/the-best-local-coding-models-for)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 23 | Qwen2.5-Coder 1.5B (FIM autocomplete) | `Qwen/Qwen2.5-Coder-1.5B` | C | E | L | U |
| 24 | Devstral Small 2 24B (agentic, multi-file) | `mistralai/Devstral-Small-2-24B-Instruct-2512` | C | H–M | L | V |
| 25 | Qwen3-Coder 30B-A3B (fast MoE) | `Qwen/Qwen3-Coder-30B-A3B-Instruct` | C | H–M | L | P |
| 26 | Qwen3-Coder-Next (repo-scale agent, ~52 GB) | `Qwen/Qwen3-Coder-Next` | C? | M (64 GB+) | L | P |

### Vision, OCR and document parsing (8)

PaddleOCR-VL is the small-size accuracy leader:

- It is 0.9B, Apache-2.0 and ships an official GGUF sibling for each version. v1.8 was released 31 August 2026 ([HF API: PaddleOCR-VL](https://huggingface.co/api/models?author=PaddlePaddle&search=PaddleOCR-VL&sort=createdAt&direction=-1&limit=15)).
- v1.6 scored 96.33 overall on OmniDocBench ([vdf.ai](https://vdf.ai/blog/best-local-ocr-models/)).
- olmOCR 2 is better for English batch archives. DeepSeek-OCR 2 is the speed and long-document option.

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 27 | PaddleOCR-VL 1.8 (tables, formulas, multilingual) | `PaddlePaddle/PaddleOCR-VL-1.8` (+ `-GGUF`) | C | E | L | V |
| 28 | Granite Docling v2 (PDF to Markdown/DocTags) | `ibm-granite/granite-docling-v2-2b` | C? | E–B | Py | P |
| 29 | DeepSeek-OCR 2 (fast, long docs) | `deepseek-ai/DeepSeek-OCR-2` | C? (MIT from memory) | B | Py | P |
| 30 | olmOCR 2 7B (English batch PDFs) | `allenai/olmOCR-2-7B-1025` (community GGUF) | C? | B–H | Py/L | P |
| 31 | GLM-OCR (lightweight) | `zai-org/GLM-OCR` | ? | E | Py | P |
| 32 | Granite Vision 5.0 4B (charts, forms) | `ibm-granite/granite-vision-5.0-4b` (+ `-GGUF`) | C? | E–B | L | P |
| 33 | Molmo3 8B / 4B (pointing, grounding) | `allenai/Molmo3-8B` | ? | B | Py | P |
| 34 | LFM3-VL 2B (fast Eco VLM) | `LiquidAI/LFM3-VL-2B` | C\*? | E | L | P |

### Embeddings and rerankers for local RAG (9)

Qwen3-Embedding paired with Qwen3-Reranker is the strongest permissive stack. The Qwen paper reports its 4B and 8B embedders as best in class ([arXiv 2506.05176](https://arxiv.org/pdf/2506.05176)). Guide consensus names BGE-M3 (MIT) as the pick for hybrid dense-plus-sparse retrieval ([agentpedia](https://agentpedia.codes/blog/best-embedding-and-reranker-models-for-rag-agents-2026)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 35 | Qwen3-Embedding 0.6B (default embedder) | `Qwen/Qwen3-Embedding-0.6B` | C (memory) | E | L | P |
| 36 | Qwen3-Embedding 4B | `Qwen/Qwen3-Embedding-4B` | C (memory) | B | L | P |
| 37 | Qwen3-Embedding 8B | `Qwen/Qwen3-Embedding-8B` | C (memory) | H–M | L | P |
| 38 | Qwen3-Reranker 0.6B | `Qwen/Qwen3-Reranker-0.6B` | C (memory) | E | Py/L | P |
| 39 | Qwen3-Reranker 4B | `Qwen/Qwen3-Reranker-4B` | C (memory) | H | Py | P |
| 40 | EmbeddingGemma 2 (tiny) | `google/embeddinggemma-2` (`unsloth/embeddinggemma-2-GGUF`) | ? (v1 used Gemma terms) | E | L | P |
| 41 | BGE-M3 (hybrid dense + sparse) | `BAAI/bge-m3` | C | E | L/ORT | P |
| 42 | Qwen3-VL-Embedding 2B + Qwen3-VL-Reranker 2B (screenshots, PDF pages) | `Qwen/Qwen3-VL-Embedding-2B`, `Qwen/Qwen3-VL-Reranker-2B` | C? | B | Py | P |
| 43 | Nemotron 3.5 Rerank 1B | `nvidia/Nemotron-3.5-Rerank-1B-BF16` | C\*? (NVIDIA Open Model License) | E–B | Py | P |

### Text translation (6)

Tencent Hy-MT3 (17 November 2026) comes in 1.8B, 7B and 30B-A3B sizes. All three are ungated, with official GGUFs ([HF API: Tencent MT](https://huggingface.co/api/models?author=tencent&search=MT&sort=createdAt&direction=-1&limit=20)). The license is unverified, and earlier Hunyuan licenses excluded the EU, UK and South Korea, so treat Hy-MT3 as potentially region-restricted until checked.

TranslateGemma (4B/12B/27B) is **manually gated** ([HF API: translategemma](https://huggingface.co/api/models?search=translategemma&sort=downloads&direction=-1&limit=15)). NLLB-200 is the classic 200-language option, but it is non-commercial.

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 44 | Hy-MT3 1.8B | `tencent/Hy-MT3-1.8B` (+ `-GGUF`) | C\*? (Hunyuan) | E | L | P |
| 45 | Hy-MT3 7B | `tencent/Hy-MT3-7B` (+ `-GGUF`) | C\*? | B | L | P |
| 46 | Hy-MT3 30B-A3B (best local MT) | `tencent/Hy-MT3-30B-A3B` (+ `-GGUF`) | C\*? | M | L | P |
| 47 | TranslateGemma 4B / 12B (55 languages) | `google/translategemma-4b-it`, `-12b-it` | C\*? Gemma terms, G | E–H | L | P |
| 48 | MADLAD-400 3B (400+ languages) | `google/madlad400-3b-mt` | C (memory) | E–B | CT2/Py | U |
| 49 | NLLB-200 distilled 600M | `facebook/nllb-200-distilled-600M` | **NC** | E | CT2 | U |

### Speech-to-text, diarization and VAD (13)

Krisp's December 2026 tracker shows what matters for tiering:

- **Parakeet TDT 0.6B v2:** 6.93% WER at about 6,148× real time (RTFx).
- **Parakeet TDT 0.6B v3:** 7.04% WER at 6,322× real time.
- **Qwen3-ASR 1.7B:** 6.15% WER, the most accurate of the group.
- **Whisper large-v3-turbo:** 8.75% WER at RTFx 809, and still the 99-language fallback.

([Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker)). In practice ASR is never the bottleneck on any GPU tier; language coverage is the constraint. pyannote's community-1 diarization pipeline is gated, CC-BY-4.0, runs on CPU by default, and is fully offline after a local clone ([pyannote card](https://huggingface.co/pyannote/speaker-diarization-community-1)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 50 | Whisper large-v3-turbo (~99 languages) | `openai/whisper-large-v3-turbo` | C | E (int8)–B | W/CT2 | P |
| 51 | Whisper large-v3 (+ speech translation to English) | `openai/whisper-large-v3` | C | B–H | W/CT2 | P |
| 52 | faster-whisper large-v3 (CT2 int8) | `Systran/faster-whisper-large-v3` | C | E–B | CT2 | U |
| 53 | Distil-Whisper large-v3.5 (English) | `distil-whisper/distil-large-v3.5` | C | E | W/ORT | U |
| 54 | Parakeet TDT 0.6B v3 (25 EU languages) | `nvidia/parakeet-tdt-0.6b-v3` | C\* (CC-BY) | E | SO | P |
| 55 | Parakeet TDT 0.6B v2 (English) | `nvidia/parakeet-tdt-0.6b-v2` | C\* (CC-BY) | E | SO | P |
| 56 | Canary 1B v2 (ASR + EU speech translation) | `nvidia/canary-1b-v2` | C\* (CC-BY) | B | Py (NeMo) | P |
| 57 | Canary-Qwen 2.5B | `nvidia/canary-qwen-2.5b` | C\* (CC-BY) | B | Py (NeMo) | P |
| 58 | Qwen3-ASR 1.7B / 0.6B (Mandarin-strong) | `Qwen/Qwen3-ASR-1.7B` | C? | E–B | Py | U |
| 59 | Voxtral Mini 3B (ASR + audio Q&A) | `mistralai/Voxtral-Mini-3B-2507` | C? | H | Py | P |
| 60 | Moonshine base/tiny (live dictation) | `UsefulSensors/moonshine-base` | C (English); C\* (other languages) | E | SO/ORT | U |
| 61 | pyannote community-1 (diarization) | `pyannote/speaker-diarization-community-1` | C\* (CC-BY), G | E | Py | V |
| 62 | Silero VAD v5 | `snakers4/silero-vad` (GitHub) | C | E | ORT | U |

### Text-to-speech and voice cloning (18)

The license audit is the key input here. The top of the TTS arenas is increasingly held by non-commercial or hosted-only models: Breeze TTS 2, Fish S2 Pro, Voxtral TTS and Higgs Audio V3 ([local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)). The commercially safe leaders are Qwen3-TTS (Apache-2.0, 10 languages, 3-second cloning), VoxCPM2 (Apache-2.0, 30 languages, CPU via GGUF), Fun-CosyVoice3, Step-Audio-EditX, Kokoro and Chatterbox ([Voiceen license check, Dec 2026](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)).

Qwen3-TTS-12Hz-1.7B-Base is 4.54 GB and the 0.6B is 2.52 GB ([Simon Willison](https://simonwillison.net/2026/Jan/22/qwen3-tts)). Chatterbox is reported "retired research since August 2026". The 7B VibeVoice was withdrawn, so copies should be treated as unlicensed ([local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 63 | Kokoro 82M (preset voices, CPU) | `hexgrad/Kokoro-82M` | C | E | SO/ORT | V |
| 64 | Piper voices (fast, CPU) | `rhasspy/piper-voices` (code `OHF-Voice/piper1-gpl`) | C\* per voice; GPL code | E | SO | P |
| 65 | Qwen3-TTS 0.6B Base (3 s cloning) | `Qwen/Qwen3-TTS-12Hz-0.6B-Base` | C | E–B | Py | V |
| 66 | Qwen3-TTS 1.7B Base / CustomVoice | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | C | B | Py | V |
| 67 | VoxCPM2 (30 languages, 48 kHz, cloning) | `openbmb/VoxCPM2` | C (card bans impersonation) | E (GGUF CPU)–B | Py/L-omni | V |
| 68 | Fun-CosyVoice3 0.5B (bi-streaming cloning) | `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` | C | B | Py | V |
| 69 | Step-Audio-EditX (emotion/style editing) | `stepfun-ai/Step-Audio-EditX` | C | B | Py | P |
| 70 | Chatterbox (23 languages, watermarked, unmaintained) | `ResembleAI/chatterbox` | C | E–B | Py | V |
| 71 | IndexTTS-2 (duration control for dubbing) | `IndexTeam/IndexTTS-2` | C\* (bilibili caps) | B–H | Py | V |
| 72 | Higgs Audio v2 (expressive multi-speaker) | `bosonai/higgs-audio-v2-generation-3B-base` | C\* (100k-user cap + notice) | H–M | Py | V |
| 73 | VibeVoice 1.5B (90-minute podcasts) | `microsoft/VibeVoice-1.5B` | **NC** (MIT, but card says research only) | B | Py | V |
| 74 | Dia2 2B / Dia 1.6B (dialogue tags) | `nari-labs/Dia2-2B` | C? (card says research/education) | B | Py | V |
| 75 | Kyutai TTS 1.6B (English/French streaming) | `kyutai/tts-1.6b-en_fr` | C\* (CC-BY) | B | Py/Rust | V |
| 76 | Orpheus 3B (emotive tags) | `canopylabs/orpheus-3b-0.1-ft` | C? (Llama-based), G | B | L/Py | V |
| 77 | Zonos v0.1 (44 kHz cloning) | `Zyphra/Zonos-v0.1-transformer` | C | B | Py | V |
| 78 | NeuTTS Air (on-device cloning) | `neuphonic/neutts-air` | C, G, watermarked | E | L/Py | V |
| 79 | F5-TTS (cloning) | `SWivid/F5-TTS` | **NC** weights | E–B | Py | V |
| 80 | XTTS-v2 (17 languages, dubbing workhorse) | `coqui/XTTS-v2` | **NC** (Coqui CPML) | E–B | Py | V |

### Voice conversion and speech-to-speech translation (5)

Seed-VC does zero-shot conversion from a 1–30 second reference. Its authors report it beats OpenVoice and CosyVoice on similarity, while RVC often wins on audio quality ([Seed-VC EVAL](https://raw.githubusercontent.com/Plachtaa/seed-vc/51383ef/EVAL.md)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 81 | Seed-VC (zero-shot and singing conversion) | `Plachta/Seed-VC` | C? (GPL-3.0 code) | B | Py | P |
| 82 | RVC v2 (per-voice trained conversion) | `lj1995/VoiceConversionWebUI` | C (memory); voice rights apply | E–B | Py/ORT | U |
| 83 | OpenVoice V2 (tone-colour converter) | `myshell-ai/OpenVoiceV2` | C (memory) | E | Py | U |
| 84 | SeamlessM4T v2 (speech to speech/text) | `facebook/seamless-m4t-v2-large` | **NC** | H | Py | U |
| 85 | Hibiki 2B (streaming FR→EN, keeps voice) | `kyutai/hibiki-2b-pytorch-bf16` | C\* (CC-BY) | H | Py | U |

### Music, sound effects and audio cleanup (11)

ACE-Step 1.5 is the practical music pick: MIT code and weights, commercial use of outputs, under 4 GB of VRAM. LeVo 2 sounds best but is academic-only ([it-jim, Dec 2026](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)). Stable Audio Open allows commercial use under $1M annual revenue ([Stability AI](https://stability.ai/news/stable-audio-open-research-paper)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 86 | ACE-Step 1.5 (songs with lyrics) | `ACE-Music/Ace-Step1.5` (v1 was `ACE-Step/`) | C | E (4 GB GPU)–H (XL) | Py | P |
| 87 | DiffRhythm 2 (full songs) | `ASLP-lab/DiffRhythm2` | C | B | Py | V |
| 88 | YuE (5-minute songs, slow) | `m-a-p/YuE-s1-7B-anneal-en-cot` | C | M | Py | P |
| 89 | LeVo 2 (best open quality) | `lglg666/SongGeneration-v2-large` | **NC** | H–M | Py | V |
| 90 | MusicGen small/medium/large | `facebook/musicgen-small` etc. | **NC** weights | E–H | Py | U |
| 91 | Stable Audio Open 1.0 / small (loops, SFX) | `stabilityai/stable-audio-open-1.0` | C\* (<$1M revenue), G | E–B | Py | P |
| 92 | TangoFlux (text to SFX) | `declare-lab/TangoFlux` | **NC** | B | Py | V |
| 93 | MMAudio (video-synced Foley) | `hkchengrex/MMAudio` | ? | B–H | Py | U |
| 94 | Mel-Band RoFormer (vocal/instrumental stems) | via `python-audio-separator` (e.g. `KimberleyJSN/melbandroformer`) | ? (often unstated) | E–B | Py | U |
| 95 | Demucs v4 htdemucs (4 stems) | `facebookresearch/demucs` (GitHub) | C | E | Py/ORT | U |
| 96 | DeepFilterNet3 (real-time denoise) | `Rikorose/DeepFilterNet` (GitHub) | C | E | ORT/Rust | U |

### Text-to-image (17)

The open leaderboard changes monthly. Ming-Image-0.2-Design (MIT) took #1 on the Artificial Analysis open-weights board in late November, ahead of Qwen-Image-2.1 and FLUX 3 Image Klein ([gpuwerk, Dec 2026](https://gpuwerk.com/blog/local-image-generation-models/)).

The licenses at the top vary widely:

- **FLUX 3 Image Klein:** gated; outputs may be used commercially only by users under US$5M revenue ([FLUX 3 Klein card](https://huggingface.co/black-forest-labs/flux-3-image-klein)).
- **Qwen-Image-2.1:** non-commercial.
- **Z-Image-Turbo:** Apache-2.0, ~3 seconds per image on an RTX 4090, with Q4 GGUFs around 5 GB.

On CPU, only distilled UNets are practical. SDXS-512 takes 0.82 s and SD1.5-LCM about 3.8 s on an i7-12700 with OpenVINO ([fastsdcpu](https://github.com/rupeshs/fastsdcpu)). stable-diffusion.cpp supports nearly every model in this table, on CPU, CUDA, Vulkan and SYCL ([sd.cpp](https://github.com/leejet/stable-diffusion.cpp)).

| # | Model | HF repo (+ quant) | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 97 | Z-Image-Turbo (6B, 8–9 steps) | `Tongyi-MAI/Z-Image-Turbo` (`leejet/Z-Image-Turbo-GGUF`) | C | B (GGUF)–H | SD/CU | V |
| 98 | FLUX 3 Image Klein (gen + edit) | `black-forest-labs/flux-3-image-klein` | C\* (<$5M), G | H–M | SD/CU | V |
| 99 | FLUX.2 [klein] 4B | `black-forest-labs/FLUX.2-klein-4B` | C | B–H | SD/CU | V |
| 100 | FLUX.2 [klein] 9B | `black-forest-labs/FLUX.2-klein-9B` | **NC** | M | SD/CU | V |
| 101 | FLUX.2 [dev] 32B | `black-forest-labs/FLUX.2-dev` | **NC** (outputs usable commercially) | M (quantized) | SD/CU | V |
| 102 | Qwen-Image-2512 (20B) | `Qwen/Qwen-Image-2512` | C | H (GGUF)–M | SD/CU | V |
| 103 | Qwen-Image-2.1 (~7B) | `Qwen/Qwen-Image-2.1` | **NC** | H–M | SD/CU | V |
| 104 | Ming-Image-0.2-Design (#1 open, Dec) | `inclusionAI/Ming-Image-0.2-Design` | C | M (19 GB int8) | SD/CU | V |
| 105 | HiDream-O1-Image (8B) | `HiDream-ai/HiDream-O1-Image` | C | H–M (VRAM unknown) | SD | V |
| 106 | ERNIE-Image (8B, Turbo) | `baidu/ERNIE-Image` | C | H (est.) | SD | V |
| 107 | FLUX.1 [dev] | `black-forest-labs/FLUX.1-dev` (`city96/FLUX.1-dev-gguf`) | **NC**, G | B (Q4)–H | SD/CU | P |
| 108 | FLUX.1 [schnell] | `black-forest-labs/FLUX.1-schnell` | C | B–H | SD/CU | U |
| 109 | SD 3.5 Medium / Large | `stabilityai/stable-diffusion-3.5-medium`, `-large` | C\* (<$1M), G | B–H | SD/CU | P |
| 110 | SDXL 1.0 base (+ finetunes) | `stabilityai/stable-diffusion-xl-base-1.0` | C (OpenRAIL++) | B | SD/CU | U |
| 111 | SDXL-Lightning (1–4 steps) | `ByteDance/SDXL-Lightning` | C (OpenRAIL++) | E (CPU)–B | SD | U |
| 112 | SD 1.5 + LCM-LoRA / SDXS | `stable-diffusion-v1-5/stable-diffusion-v1-5`, `IDKiro/sdxs-512-0.9` | C (OpenRAIL-M) | E | SD/ORT | U |
| 113 | Chroma1-HD | `lodestones/Chroma1-HD` | C (memory) | B–H | SD/CU | U |

### Image editing, control, identity and inpainting (9)

Qwen-Image-Edit-2511 (Apache-2.0) is the strongest commercially safe editor. Identity tools carry a hidden trap: InstantID and PuLID download InsightFace face models, which are research-only ([aiofm](https://aiofm.info/en/guides/pulid-vs-instantid-vs-faceid)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 114 | Qwen-Image-Edit-2511 | `Qwen/Qwen-Image-Edit-2511` (GGUF `QuantStack/...`) | C | H (GGUF)–M | SD/CU | P |
| 115 | FLUX.1 Kontext [dev] | `black-forest-labs/FLUX.1-Kontext-dev` | **NC**, G | B–H | SD/CU | U |
| 116 | Step1X-Edit v1.2 | `stepfun-ai/Step1X-Edit-v1p2` | C | M (18 GB with offload) | Py | P |
| 117 | OmniGen2 | `OmniGen2/OmniGen2` | C? | H | Py/CU | U |
| 118 | Qwen-Image ControlNet Union (canny, depth, pose) | `InstantX/Qwen-Image-ControlNet-Union` | C | H | CU | V |
| 119 | SDXL ControlNet Union ProMax | `xinsir/controlnet-union-sdxl-1.0` | C? | B | CU | U |
| 120 | IP-Adapter (SD1.5/SDXL) | `h94/IP-Adapter` (FaceID variant NC via InsightFace) | C / NC | E–B | SD/CU | U |
| 121 | PhotoMaker V2 | `TencentARC/PhotoMaker-V2` | C? | B | SD | U |
| 122 | LaMa (fast object removal) | big-lama via IOPaint / ONNX ports | C? | E | ORT | U |

### Image utilities: upscaling, background removal, segmentation, depth (8)

BiRefNet (MIT) is the commercially safe background remover. RMBG-2.0 is CC BY-NC, and rembg defaults to it, so wrapping it in MIT code does not change the weights license ([Bria](https://bria.ai/blog/self-hostable-background-removal-model-licenses)). SAM 3 is gated under a custom SAM License ([SAM 3 card](https://huggingface.co/facebook/sam3)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 123 | Real-ESRGAN x4plus / anime | `xinntao/Real-ESRGAN` release files | C (BSD-3) | E | SD/ncnn/ORT | U |
| 124 | GFPGAN v1.4 (face restore) | `TencentARC/GFPGANv1` | C? | E | ORT/Py | U |
| 125 | BiRefNet (+ lite, HR) | `ZhengPeng7/BiRefNet` | C | E–B | ORT | V |
| 126 | RMBG-2.0 | `briaai/RMBG-2.0` | **NC** | E–B | ORT | V |
| 127 | SAM 3 (text-prompted segmentation) | `facebook/sam3` | ? (SAM License), G | B | Py | V |
| 128 | SAM 2.1 tiny/large | `facebook/sam2.1-hiera-tiny` | C? | E–B | ORT/Py | U |
| 129 | Depth Anything 3 Small/Base | `depth-anything/da3-small` (ONNX `SpatialHub/depth-anything-3-onnx`) | C (Large/Giant are NC; sources conflict) | E | ORT | V |
| 130 | Florence-2 (captions, detection, legacy) | `microsoft/Florence-2-large` | C? | E | ORT/Py | U |

### Video generation, upscaling and interpolation (12)

Wan 2.2 (Apache-2.0) is the backbone. **Wan 2.5, 2.6 and 3.0 are not open-weight**: as of 4 November 2026 no weights had been published, and ComfyUI offers Wan 3.0 only as an API node ([vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)).

Two models need warnings:

- **LTX-2.5** generates synchronized audio. It is free under $10M revenue, but the official minimum is 32 GB VRAM ([LTX](https://ltx.io/model/open-source)).
- **MiniMax H3** excludes the US, EU, UK and South Korea, so it is left out.

Low-VRAM generation is possible but slow:

- **FramePack** makes 60-second clips in about 6 GB, with constant VRAM regardless of length ([Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/framepack-can-generate-ai-videos-locally-with-just-6gb-of-vram)).
- **Wan 2.2 TI2V-5B** runs on 8 GB with offloading, taking about 9 minutes for 5 seconds of 720p.

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 131 | Wan 2.2 TI2V-5B | `Wan-AI/Wan2.2-TI2V-5B` | C | B | CU/SD/WG | V |
| 132 | Wan 2.2 A14B T2V / I2V (27B MoE) | `Wan-AI/Wan2.2-T2V-A14B` (`Comfy-Org/Wan-2.2`) | C | H (offload)–M | CU/SD/WG | V |
| 133 | Wan 2.1 T2V 1.3B | `Wan-AI/Wan2.1-T2V-1.3B` | C | B | CU/WG | U |
| 134 | Wan 2.1 VACE 1.3B/14B (reference/pose control) | `Wan-AI/Wan2.1-VACE-1.3B` | C | B–H | CU | U |
| 135 | Wan 2.2 Animate-14B / S2V-14B | `Wan-AI/Wan2.2-Animate-14B` | C | H (GGUF)–M | CU | U |
| 136 | LTX-2.5 (22B, native audio) | `Lightricks/LTX-2.5` | C\* (<$10M), G | M (32 GB official) | CU/Py | V |
| 137 | LTX-Video 0.9.x (2B / 13B distilled) | `Lightricks/LTX-Video` | C\* | B–H | CU/Py | U |
| 138 | HunyuanVideo 1.5 (8.3B) | `tencent/HunyuanVideo-1.5` | C\* (**excludes EU/UK/KR**) | B (WanGP)–H | CU/SD/WG | V |
| 139 | FramePack (long I2V, 6 GB) | `lllyasviel/FramePackI2V_HY` | C\* (inherits Tencent) | B | Py | P |
| 140 | Kandinsky 6.0 Lite (3B) | `kandinskylab/Kandinsky-6.0-Lite-5s-Diffusers` | C | H | Py | V |
| 141 | SeedVR2 3B/7B (video/image restoration) | `ByteDance-Seed/SeedVR2-3B` (`numz/SeedVR2_comfyUI`, `cmeka/SeedVR2-GGUF`) | C | B (GGUF, slow)–H | CU/SD | P |
| 142 | RIFE (frame interpolation) | `hzwer/Practical-RIFE` (GitHub) | C | E | ncnn/CU | U |

### Talking heads and lip-sync (5)

LatentSync 1.6 is described as "the preferred local baseline for existing-video dubbing". InfiniteTalk (built on Wan 2.1 14B) leads full audio-driven talking video ([instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)). LatentSync's license is disputed: Apache-2.0 according to one source, OpenRAIL++ on the 1.5 card ([LTX blog](https://ltx.io/blog/open-source-lip-sync-models)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 143 | LatentSync 1.5 / 1.6 (dub existing video) | `ByteDance/LatentSync-1.6` | C? (disputed) | B (1.5)–M (1.6, 18 GB) | Py/CU | P |
| 144 | MuseTalk 1.5 (real-time lip-sync) | `TMElyralab/MuseTalk` | C | B | Py/CU | P |
| 145 | InfiniteTalk (long talking video) | `MeiGen-AI/InfiniteTalk` | C (one source) | H–M | CU | P |
| 146 | LivePortrait (expression retarget) | `KwaiVGI/LivePortrait` | C code; InsightFace **NC** | E–B | Py/CU | U |
| 147 | EchoMimic V2 (half-body avatar) | `BadToBest/EchoMimicV2` | C? | H | Py | U |

### 3D, rigging, motion and sprites (10)

GLB is the de facto output format of image-to-3D models ([triposr.org](https://triposr.org/blog/hunyuan3d-vs-trellis)).

The two leading models each come with a catch:

- **TRELLIS.2** is MIT, but it needs 24 GB, is verified on Linux only, and compiles CUDA extensions.
- **Hunyuan3D 2.1** needs 10 GB for shape and 29 GB for shape plus texture. Its license excludes the EU, UK and South Korea and bars training other models on its outputs ([Hunyuan3D-2.1 README](https://raw.githubusercontent.com/Tencent-Hunyuan/Hunyuan3D-2.1/main/README.md)).

Newer Hunyuan3D versions (2.5/3.x) are API-only ([cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026)).

| # | Model | HF repo | Lic | Tier | RT | Status |
|---|---|---|---|---|---|---|
| 148 | TRELLIS.2 4B (PBR GLB, 4K textures) | `microsoft/TRELLIS.2-4B` | C (nvdiffrast under NVIDIA terms) | M (Linux-verified) | Py/CU | V |
| 149 | TRELLIS v1 (mesh/Gaussians) | `microsoft/TRELLIS` | C | H | Py/CU | P |
| 150 | Hunyuan3D 2.1 (shape + PBR paint) | `Tencent-Hunyuan/Hunyuan3D-2.1` | C\* (**excludes EU/UK/KR**, 1M MAU) | H (shape)–M | Py/CU | V |
| 151 | Hunyuan3D-2mini (0.6B shape, ~5 GB) | `tencent/Hunyuan3D-2mini` | C\* (Tencent community) | B | Py/CU | V |
| 152 | TripoSR (vertex colours, CPU fallback) | `stabilityai/TripoSR` | C | E–B | Py | V |
| 153 | Pixal3D (pixel-aligned textured GLB) | `TencentARC/Pixal3D` | C | B–H | CU | P |
| 154 | Stable Fast 3D (UV-textured mesh in ~1 s) | `stabilityai/stable-fast-3d` | C\* (<$1M), G | B | Py | U |
| 155 | UniRig + Make-It-Animatable (auto-rig) | `VAST-AI/UniRig`, `jasongzy/Make-It-Animatable` | C | B (8 GB+) | Py/CU | P |
| 156 | HY-Motion 1.0 (text to animated FBX) | `tencent/HY-Motion-1.0` | C\* (Tencent; check territory) | M (H experimental) | CU | P |
| 157 | Pixel-art sprite LoRA (FLUX.2-klein-4B) | `limbicnation/pixel-art-lora` | ? (base is Apache) | B | SD/CU | P |

Three judgments shape how this catalog should be presented:

- **License and region filters are core features, not footnotes.** Roughly a quarter of the entries are NC, gated or region-restricted, so default views should show license and region badges and offer a "commercial-safe only" toggle.
- **Several "leaders" are deliberately omitted:** MiniMax H3 and H3-Image (region-excluded), Fish S2 Pro and Voxtral TTS (Krisp says they lack downloadable weights), Wan 2.5+ (API-only), and VibeVoice 7B (withdrawn).
- **The catalog must be refreshed monthly.** The image leaderboard alone changed leaders in September, October and November 2026 ([gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)).

## Starter pipelines: eight use cases, four tiers, models loaded one at a time

Every pipeline below assumes the engine runs steps **sequentially on one GPU**: each model is evicted before the next loads. That is what lets an 8 GB card run a five-model dubbing chain. Chains use commercially safe models by default, with NC alternatives offered behind a warning.

The dubbing shape is well established in open projects. In order, the steps are:

1. Separate vocals from background.
2. Transcribe with word timestamps.
3. Diarize speakers.
4. Translate with a local LLM.
5. Re-voice each speaker with a zero-shot clone.
6. Time-stretch to fit the original timing.
7. Remix with the background.
8. Optionally, lip-sync.

([Root1V](https://github.com/Root1V/ai-video-dubbing-pipeline); [karup](https://github.com/karup/video-dubbing-translator)). pyVideoTrans is the most mature turnkey reference and ships a Windows .exe ([localaimaster](https://localaimaster.com/blog/local-ai-video-dubbing)).

The 3D character chain is also documented. Qwen-Image produces the concept, Pixal3D turns it into a GLB, Make-It-Animatable/UniRig produces a rigged FBX, and HY-Motion produces an animated FBX for Blender. That chain needs 8 GB for static props and about 32 GB for the full animated pipeline ([yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)).

| Use case | Eco (CPU / ≤4 GB) | Balanced (6–8 GB) | High (12–16 GB) | Max (24 GB+) |
|---|---|---|---|---|
| **Voice Studio: dub a video** | Demucs or RoFormer stems (CPU) → faster-whisper turbo int8 or Parakeet v3 → pyannote community-1 → Hy-MT3-1.8B or Qwen3.5-4B → VoxCPM2 GGUF clone (CPU), or Kokoro preset voices → ffmpeg time-fit + remix. No lip-sync. | Same front end → Hy-MT3-7B or Qwen3.5-9B context-aware translation → Qwen3-TTS-1.7B-Base clone per speaker → MuseTalk or LatentSync 1.5 lip-sync | Whisper large-v3 → Gemma 4 12B translation → IndexTTS-2 (duration control) or Qwen3-TTS → LatentSync 1.5 | Qwen3.8-27B translation with glossary → IndexTTS-2 or Higgs Audio v2 → LatentSync 1.6 (18 GB), or InfiniteTalk to regenerate talking shots |
| **Audiobook / podcast** | Qwen3.5-4B or Granite 4.2 3B tags speakers per quote → Kokoro voice bank → loudness normalize | Qwen3.5-9B writes a two-host script → Qwen3-TTS CustomVoice or Dia2 → ACE-Step 1.5 jingle → DeepFilterNet | gpt-oss-20b or Gemma 4 12B script → Dia2 or Qwen3-TTS (VibeVoice-1.5B as an NC option) → Stable Audio Open bed | Gemma 4 26B-A4B → Higgs Audio v2 multi-speaker → ACE-Step XL or YuE music |
| **Image creation and editing** | SD1.5-LCM/SDXS (1–5 s on CPU) or SDXL-Lightning → BiRefNet-lite → Real-ESRGAN → LaMa cleanup | Z-Image-Turbo Q4–Q6 GGUF or FLUX.2 klein 4B → BiRefNet → Real-ESRGAN; SDXL + ControlNet Union for pose/depth | Z-Image-Turbo FP8, FLUX.2 klein 4B or FLUX 3 Klein (gated, <$5M) → Qwen-Image-Edit-2511 GGUF → SeedVR2 upscale | Qwen-Image-2512 FP8 or Ming-Image int8 → Qwen-Image-Edit-2511 + Qwen ControlNet Union → SeedVR2 7B |
| **Video / animation** | No generation. LivePortrait animates a portrait; RIFE interpolates; Real-ESRGAN (ncnn) upscales | LLM shot list → Z-Image storyboard frames → Wan 2.2 TI2V-5B (~9 min per 5 s) or FramePack → RIFE → Kokoro/Qwen3-TTS → MuseTalk | Wan 2.1/2.2 14B fp8/GGUF I2V, with VACE for character consistency → SeedVR2 3B → InfiniteTalk GGUF or LatentSync 1.5 → MMAudio Foley | Wan 2.2 A14B, or LTX-2.5 with native audio → SeedVR2 7B → InfiniteTalk 720p or LatentSync 1.6 |
| **3D game assets** | SDXL-Lightning concept → BiRefNet → TripoSR (CPU, vertex colours) → decimate → GLB | FLUX.2 klein 4B concept (T-pose, arms apart) → BiRefNet → Hunyuan3D-2mini shape or SF3D → UniRig → GLB/FBX; pixel-art LoRA for sprites | Qwen-Image or FLUX.2 klein → TRELLIS v1 or Hunyuan3D 2.1 shape → UniRig / Make-It-Animatable → Blender export; SpriteForge sheets via Qwen-Image-Edit | Qwen-Image-2512 → TRELLIS.2, Hunyuan3D 2.1 shape+paint or Pixal3D → UniRig → HY-Motion → animated FBX |
| **Coding assistant** | Qwen2.5-Coder-1.5B FIM autocomplete + Qwen3.5-4B chat + Qwen3-Embedding-0.6B repo index | Qwen3.5-9B or Granite 4.2 8B chat/tools + 1.5B FIM | gpt-oss-20b, or Devstral Small 2 (tight) agentic + FIM | Qwen3.8-27B or Qwen3-Coder-30B-A3B; with 64 GB+, Qwen3-Coder-Next or Qwen4-35B-A3B |
| **Documents / OCR** | PaddleOCR-VL-1.8 GGUF → Granite 4.2 3B or Qwen3.5-4B extraction to JSON | PaddleOCR-VL or DeepSeek-OCR-2 → Granite Docling v2 Markdown → Qwen3.5-9B Q&A → Hy-MT3 translate | olmOCR-2-7B (English batches) → Granite Vision 5.0 for charts → Gemma 4 12B | PaddleOCR-VL/olmOCR → Qwen3.8-27B long-document Q&A (262K context) |
| **Local RAG** | Qwen3-Embedding-0.6B or EmbeddingGemma 2 → Qwen3-Reranker-0.6B → Qwen3.5-4B | Qwen3-Embedding-4B + BGE-M3 hybrid → Nemotron Rerank 1B → Granite 4.2 8B | + Qwen3-Reranker-4B and Qwen3-VL-Embedding for screenshots → gpt-oss-20b or Gemma 4 12B | Qwen3-Embedding-8B + Reranker-4B → Gemma 4 26B-A4B or Qwen3.8-27B |

A few caveats hold across this table. Eco-tier video is intentionally limited, because no source showed text-to-video generation working on CPU in any usable time. The Balanced timing figures are estimates: no measured 6–8 GB timings for DiT image models were found ([gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)). And AI-generated 3D output is "an editable starting point, not production-ready". Crossed arms or hidden hands merge into the torso and break rigging ([yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)). The 3D templates should therefore force T-pose concept prompts and include a decimation step.

## Competitors each cover one or two of the six pillars

The field splits three ways:

- **LLM runners:** Ollama, LM Studio, Jan, LocalAI, AnythingLLM, Lemonade, Foundry Local.
- **Image/video managers:** ComfyUI and its Desktop and Manager, Stability Matrix, SwarmUI, Invoke.
- **Generic launchers:** Pinokio.

Being free is not a differentiator. LM Studio has been free for work since July 2025 ([LM Studio](https://www.lmstudio.ai/blog/free-for-work)), and Pinokio, Jan and Ollama are open source.

| App | License (GitHub API, Dec 2026) | What it does well | What it lacks vs AI Store |
|---|---|---|---|
| Pinokio | MIT | Only "any AI app" launcher; JSON scripts using `shell.run` and per-app venvs; verified "Factory" scripts | Scripts are arbitrary code; manual vetting by one admin; no reviews or hardware fit ([GitHub](https://github.com/pinokiocomputer/pinokio)) |
| LM Studio | GUI proprietary; `lms` CLI MIT | Polished LLM UX; hot-swappable runtime packs (llama.cpp CUDA/Vulkan/ROCm, MLX) | LLM-only; closed GUI ([changelog](https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.16)) |
| Ollama | MIT (191k stars) | Easiest LLM start | Hashed blob storage seen as lock-in; slower than raw llama.cpp in community tests ([XDA](https://www.xda-developers.com/ollama-easiest-way-start-local-llms-worst-keep-running/)) |
| Jan | Apache-2.0 + attribution request | Click-a-model-to-chat | LLM-centric ([GitHub](https://github.com/janhq/jan)) |
| LocalAI | MIT | Multimodal engine; "recommended for this machine" install | Server/engine, not a store with showcase or pipelines ([GitHub](https://github.com/mudler/LocalAI)) |
| AnythingLLM | MIT | Local RAG/agents | No multimodal catalog ([GitHub](https://github.com/Mintplex-Labs/anything-llm)) |
| ComfyUI + Manager | GPL-3.0 | De facto image/video graph engine; node hub | Expert UX; custom-node dependency sprawl; old Desktop repo archived ([ComfyUI](https://github.com/Comfy-Org/ComfyUI); [Desktop](https://github.com/Comfy-Org/desktop)) |
| Stability Matrix | AGPL-3.0 source; binaries under EULA | Manages SD UIs; bundles its own uv | Stable-Diffusion-only scope ([GitHub](https://github.com/LykosAI/StabilityMatrix)) |
| Lemonade (AMD) | Apache-2.0 | OpenAI/Anthropic/Ollama-compatible server on NPUs/GPUs; CUDA since 10.7 | LLM-serving focus ([AMD](https://amd.com/en/developer/resources/technical-articles/2026/lemonade-for-local-ai.html)) |
| Foundry Local (Microsoft) | NOASSERTION | Cleanest "detect hardware → fetch matching variant" design; GA April 2026 | Intentionally small curated catalog ([Foundry blog](https://devblogs.microsoft.com/foundry/foundry-local-ga/)) |
| GPT4All, ChatRTX | MIT / archived | — | GPT4All moving to non-maintained mode; ChatRTX archived ([bestfreewebresources](https://www.bestfreewebresources.com/gpt4all-2026-still-maintained); [ChatRTX](https://github.com/NVIDIA/ChatRTX)) |

The gap has six parts:

1. A multimodal catalog covering LLM, image, video, voice and 3D.
2. A store-style showcase with media and reviews. No local-AI app with user reviews was found, though that is absence of evidence.
3. Per-model "will it run" verdicts.
4. A declarative manifest installer instead of executable scripts.
5. Cross-modal pipelines.
6. An MCP endpoint, plus prominent license and maintenance flags.

The closest single-domain analogues are pyVideoTrans for dubbing and Asset Forge for 3D. Both prove the pipelines work, but each is a one-purpose tool with Windows install friction. Asset Forge's guide warns of port clashes, a UniRig patch requirement and hard links that need both folders on the same drive ([yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)).

The strategic implication: **reuse runtimes instead of competing with them**. AI Store should embed llama.cpp and stable-diffusion.cpp directly, and drive ComfyUI as a separate process for video and 3D. Its value lies in curation, safety, verdicts and pipelines, not in inference.

## Architecture: a Rust supervisor, eight runtimes and a typed pipeline graph

### App shell

Use **Tauri 2 (Rust core) with a React or Svelte frontend**, plus a Python orchestrator that runs from a uv-managed environment rather than a PyInstaller freeze. Tauri sidecars are declared via `bundle.externalBin`, with target-triple suffixes ([Tauri docs](https://v2.tauri.app/develop/sidecar)). Two known pitfalls argue against freezing Python: an NSIS reinstall that failed to replace a sidecar, and a 71 MB PyInstaller sidecar ([tauri #15134](https://github.com/tauri-apps/tauri/issues/15134)). Electron is the proven alternative if the team is JavaScript-only, and ComfyUI Desktop uses it.

The Rust supervisor keeps a table of {runtime, model, pid, port, VRAM reservation, last_used}. It binds children to random 127.0.0.1 ports, health-checks them, and places them in a **Windows Job Object** so every child dies with the app.

For UI, a dozen **templates** cover all 157 models:

- chat
- FIM/completion server
- image generation
- image edit (canvas + mask)
- one-shot utility
- transcribe
- speak/clone
- music/SFX
- video generation
- 3D viewer
- document
- RAG workspace
- translate

**Voice Studio** is a workspace that composes the transcribe, speak, clone, convert, clean, music and dub templates.

### Hardware detection and tier rules

Read VRAM from **DXGI `DedicatedVideoMemory`**, never from WMI `AdapterRAM`. The WMI value is 32-bit and truncates near 4 GB: an RTX 5090 showed up as "4095MB" ([Adobe community](https://community.adobe.com/questions-671/adobe-apps-incorrectly-detect-only-4gb-vram-on-rtx-5090-897228); [Microsoft Learn](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/calculating-graphics-memory)). Add NVML for free VRAM, driver version, CUDA driver version and compute capability. Use py-cpuinfo or Rust feature detection for AVX2/AVX-512, and psutil or sysinfo for RAM and disk.

The brief's tiers leave gaps (5 GB, 10–11 GB, 20 GB cards). I recommend closing them as follows:

- **Eco:** no discrete GPU, or under 6 GB dedicated.
- **Balanced:** 6–11 GB.
- **High:** 12–23 GB.
- **Max:** 24 GB or more.

Users with less than 16 GB of system RAM should drop one shelf for offload-dependent models, because 14B-class video offloading assumes plenty of RAM.

The tier only chooses the default shelf. **Each model gets its own verdict**, computed as `need = weights + KV(context) + 0.5–1.5 GB overhead`:

- **"Runs great"** if need ≤ 0.9 × free VRAM.
- **"Runs slowly"** if need ≤ free VRAM + 0.7 × free RAM, using llama.cpp partial offload or diffusers offload.
- **"Too heavy"** otherwise.

Measured per-model numbers in the catalog override the formula ([diffusers memory docs](https://huggingface.co/docs/diffusers/optimization/memory)). Overrides matter because published VRAM figures conflict badly. For FLUX 3 Klein, the card says 25–31 GB, gpuwerk measured 14 GB at NVFP4, and another source claims 8 GB at INT8 ([gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)).

On the GPU vendor side:

- **NVIDIA** gets the full catalog.
- **AMD and Intel on Windows** get the native runtimes: llama.cpp Vulkan/SYCL, sd.cpp Vulkan and ONNX Runtime DirectML. PyTorch-based models should be flagged "NVIDIA-only on Windows" in v1, because Windows ROCm PyTorch is still maturing.
- **Intel iGPUs** need care: a llama.cpp issue reported Vulkan garbage output on an Arrow Lake iGPU ([llama.cpp #19327](https://github.com/ggml-org/llama.cpp/issues/19327)).

### Environment setup with one or two prompts

The two prompts can be designed so that **no admin or UAC elevation is ever required**.

1. **First run:** choose a drive. The prompt says that AI Store will download engines and models from Hugging Face into it, nothing is uploaded, and roughly X GB is free.
2. **Each install:** a card showing the license, region and commercial badges, download size, verdict and "Install". Gated models add an HF sign-in step.

Everything installs per user. The app ships a **pinned `uv.exe`**, following Stability Matrix's approach ([StabilityMatrix #1596](https://github.com/LykosAI/StabilityMatrix/issues/1596)). It installs python-build-standalone 3.12 via `uv python install`, sets `UV_PYTHON_PREFERENCE=only-managed`, and never touches the system Python. It creates one venv per **recipe hash** (Python version + torch backend + lockfile), not per model, so all diffusers models share one environment. `UV_CACHE_DIR` sits on the same volume as the environments so hardlinks dedupe torch.

Torch indexes are explicit (`cu126`, `cu130`, `cpu`, `xpu`). `--torch-backend=auto` works only with `uv pip`, not `uv sync` ([uv PyTorch guide](https://docs.astral.sh/uv/guides/integration/pytorch/)). PyTorch 2.13 made CUDA 13.0 the default and **removed the CUDA 12.8/12.9 builds** ([PyTorch 2.13](https://pytorch.org/blog/pytorch-2-13-release/)). Blackwell (RTX 50) users therefore need cu130 wheels and a recent driver.

After install, run `torch.cuda.is_available()` and automatically reinstall from the right index if it fails. "CPU-only torch on an NVIDIA box" is ComfyUI Desktop's most-reported failure ([Comfy forum](https://forum.comfy.org/t/windows-desktop-v0-8-27-would-not-start-on-my-custom-amd-nvidia-pc/4360)).

Never compile on user machines:

- Ship prebuilt wheels for SageAttention, flash-attn, spconv and nvdiffrast.
- Mark attention speedups as optional. The community triton-windows repo was archived in February 2026, and SageAttention needs hand-matched wheels ([triton-windows](https://github.com/woct0rdho/triton-windows)).
- Bundle MinGit and ffmpeg in an app `bin/` folder.

### Runtimes per category

| Category | Windows runtime | Python? |
|---|---|---|
| LLM, VLM, OCR-VLM, embeddings, GGUF translation | **llama-server** (latest b13683: CPU, CUDA 12.4/13.5, Vulkan, SYCL builds) in router mode: multiple models, load/unload without restart ([llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases); [router mode](https://deepwiki.com/ggml-org/llama.cpp/6.3-router-mode-and-model-management)) | No |
| Image gen/edit, ESRGAN, Wan/Hunyuan video GGUF, SeedVR2 | **stable-diffusion.cpp** (CPU/CUDA/Vulkan/SYCL, GGUF + safetensors) ([sd.cpp](https://github.com/leejet/stable-diffusion.cpp)) | No |
| ASR, Kokoro/Piper TTS, VAD | whisper.cpp / sherpa-onnx / CTranslate2 | No/optional |
| Background removal, depth, segmentation, inpainting, upscaling | ONNX Runtime (DirectML or CUDA EP) | No |
| Cloning TTS, diarization, music, OCR (transformers), 3D, lip-sync | uv recipes: `transformers-cu130`, `diffusers-cu130`, `nemo`, plus model-specific recipes | Yes |
| ControlNet/identity on FLUX/Qwen, Wan 14B workflows, 3D packs, InfiniteTalk | **ComfyUI headless** in one shared env with a **curated, pinned node set** (WanGP as the low-VRAM video alternative) | Yes |

Avoid shipping Ollama as a dependency. Its Vulkan defaults differ between versions and documents ([Ollama GPU docs](https://docs.ollama.com/gpu)), and llama-server gives direct control over builds and ports. Note one router-mode caveat: a reported race in `unload_lru()` can exceed `models_max` under concurrency ([issue #20137](https://github.com/ggml-org/llama.cpp/issues/20137)). The supervisor should serialize unloads.

### Downloads

Download directly from the HF CDN on the user's machine, pinned to a commit revision, using `huggingface_hub` 1.x in a small tools env. In v1, hf_xet is the default transport, `hf_transfer` was removed, and `hf cache verify` exists ([HF hub v1](https://huggingface.co/blog/huggingface-hub-v1)).

Before downloading, check disk space with `model_info(files_metadata=True)`, requiring free space greater than needed × 1.1. Afterwards, verify sha256 against the catalog. Offer a "fast download" toggle (`HF_XET_HIGH_PERFORMANCE=1`) and an HTTP fallback, since users report Xet downloads stalling ([xet-core #407](https://github.com/huggingface/xet-core/issues/407)).

Rate limits are per IP or per account over 5-minute windows. File resolver requests get the highest quotas: 3,000 anonymous and 5,000 for free accounts ([HF rate limits](https://huggingface.co/docs/hub/rate-limits)). Two rules follow. Serve all browse metadata from AI Store's own static catalog, so users never spend their API quota. And **never ship a shared app token**: store each user's fine-grained read token in Windows Credential Manager.

Keep weights in an HF-style cache on the chosen drive so other tools can reuse them, which avoids Ollama-style lock-in complaints. On Windows, symlinks need Developer Mode, so expect copy fallbacks.

### Pipeline engine and JSON format

Build a small **typed DAG executor**. Pulling in LangGraph or Prefect is overkill for a single-GPU local executor. The design borrows three ideas from ComfyUI: its API-format graph (node → inputs, as literals or links), its output caching, and websocket progress.

Port types are `text`, `image`, `audio`, `video`, `mesh3d`, `file` and `json`, plus `list<T>`. Values pass by reference (artifact paths), not bytes, and converter nodes are inserted automatically. Port and parameter schemas use JSON Schema 2020-12 so they double as MCP tool schemas ([MCP 2026-07-28 changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog)).

Before each step, the VRAM scheduler checks the catalog estimate against real free VRAM from NVML/DXGI. It evicts least-recently-used idle models via router unload, ComfyUI `/free` or a worker kill. A proposed format, offered as a design sketch rather than an existing standard:

```json
{
  "schema_version": 1,
  "id": "dub-video-commercial-safe",
  "title": "Dub a video into another language, keeping the voices",
  "min_tier": "eco",
  "inputs": { "video": {"type": "video"}, "target_lang": {"type": "text", "default": "es"} },
  "nodes": [
    {"id": "aud",  "tool": "ffmpeg.extract_audio", "inputs": {"video": "$in.video"}},
    {"id": "stem", "model": "melband-roformer-vocals", "inputs": {"audio": "aud.audio"}},
    {"id": "asr",  "model": "whisper-large-v3-turbo", "params": {"word_timestamps": true}, "inputs": {"audio": "stem.vocals"}},
    {"id": "dia",  "model": "pyannote-community-1", "inputs": {"audio": "stem.vocals"}},
    {"id": "mt",   "model": "hy-mt3-7b", "params": {"target": "$in.target_lang"}, "inputs": {"segments": "asr.segments", "speakers": "dia.turns"}},
    {"id": "tts",  "model": "qwen3-tts-1.7b-base", "foreach": "mt.segments",
                   "inputs": {"text": "$item.text", "reference_audio": "$item.speaker_clip"},
                   "requires": ["consent:voice_clone"]},
    {"id": "fit",  "tool": "audio.time_fit", "inputs": {"clips": "tts.audio", "timing": "asr.segments"}},
    {"id": "mix",  "tool": "ffmpeg.mux", "inputs": {"video": "$in.video", "voice": "fit.audio", "bed": "stem.instrumental"}}
  ],
  "outputs": { "video": "mix.video" },
  "policy": { "label_ai_generated": true, "watermark": true, "c2pa": true }
}
```

Validation has three stages before anything runs: the JSON Schema, then port-type compatibility, then a hardware verdict for every node. Each failure gets a fix suggestion, such as "swap qwen3-tts-1.7b for 0.6b on Eco". The `requires` and `policy` fields let safety rules live in the graph itself rather than in UI code.

### Natural-language pipeline planner

The user types a task, such as "turn my blog post into a narrated video with my voice". A local LLM on llama-server then emits the pipeline JSON, constrained by a JSON-schema/GBNF grammar. It receives the **installed** tools as function schemas plus a library of about 30 hand-written template pipelines as few-shot examples. The app dry-runs the validation, renders the graph and asks the user to confirm before executing.

On Balanced and above, use a 7–14B instruct model: Qwen3.5-9B, or Granite 4.2 8B, which reports BFCL v4 52.39 for tool calling ([Granite 4.2 card](https://huggingface.co/ibm-granite/granite-4.2-8b)). On Eco, fall back to template retrieval plus parameter filling, because LFM3-1.7B's card warns it is not suited to complex multi-step reasoning ([LFM3 card](https://huggingface.co/LiquidAI/LFM3-1.7B)). The research notes did not verify llama-server's current JSON-schema and tool-calling status, so prototype the planner early.

### MCP server

Target **MCP spec 2026-07-28**:

- It is stateless: no `initialize` handshake, no `Mcp-Session-Id`.
- `server/discover` is required.
- `subscriptions/listen` replaces the GET SSE endpoint.
- Long jobs use the `io.modelcontextprotocol/tasks` extension: `tools/call` returns a task handle that clients poll via `tasks/get` and can cancel.

([changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog); [SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension.md)). The official Python SDK 2.x (`MCPServer`, formerly FastMCP) serves 2025-era and 2026 clients from the same endpoint ([SDK v2](https://py.sdk.modelcontextprotocol.io/whats-new/)).

The tool surface:

- `list_models`
- `get_model`
- one tool per installed capability (e.g. `generate_image__z_image_turbo`, `transcribe__whisper_turbo`, `speak__kokoro`)
- `run_pipeline(id, inputs)`
- `plan_pipeline(task)`, which returns JSON for approval rather than executing
- `install_model`, which always needs in-app human approval

Outputs are resources (`aistore://outputs/<job>/<file>`) returned as `resource_link` plus small previews, and tools are sorted deterministically. Voice-clone tools enforce the same consent record as the UI. An MCP client must not be able to clone a voice the user has not attested.

Transport: stdio by default for desktop clients, plus Streamable HTTP bound only to 127.0.0.1, with a random bearer token and `Origin`/`Host` checks against DNS rebinding. Client support for the Tasks extension is unconfirmed, so also return synchronous results for jobs under a few seconds.

### Catalog manifest schema and hosting

Model entries and environment recipes are separate, so one torch bump updates many models. Each model has one manifest in a public GitHub repo. CI validates it against a JSON Schema, fetches HF metadata to fill sizes and sha256s, compiles a single `catalog.json` and signs it (minisign/Ed25519, or Sigstore keyless). The app embeds the public key and refuses unsigned or downgraded catalogs, enforced by a monotonic `catalog_version`. Consider TUF if rollback and freeze attacks become a concern. Proposed schema:

```json
{
  "id": "qwen3-tts-1.7b-base", "schema_version": 1, "name": "Qwen3-TTS 1.7B (voice cloning)",
  "category": "voice/tts", "tags": ["cloning", "10-languages", "streaming"],
  "source": {"hf_repo": "Qwen/Qwen3-TTS-12Hz-1.7B-Base", "revision": "<commit-sha>",
             "files": [{"path": "model.safetensors", "size": 0, "sha256": "<ci-filled>"}], "gated": false},
  "license": {"weights_spdx": "apache-2.0", "code_spdx": "apache-2.0", "commercial": "yes",
              "outputs_commercial": "yes", "conditions": [], "region_exclusions": [],
              "card_notes": "Prohibits impersonation without consent", "url": "<license-url>"},
  "runtime": {"kind": "python", "recipe": "transformers-cu130@4", "entry": "aistore_workers.tts:Qwen3TTS"},
  "io": {"inputs": [{"name": "text", "type": "text"}, {"name": "reference_audio", "type": "audio", "optional": true}],
         "outputs": [{"name": "audio", "type": "audio"}]},
  "ui": "speak-clone",
  "requirements": {"variants": [{"quant": "bf16", "vram_gb": 6, "ram_gb": 8, "disk_gb": 4.6}],
                   "verdict_overrides": {"balanced": "ok", "eco": "slow"}, "platforms": ["win-x64-cuda"],
                   "measured": {"source": "community-telemetry", "samples": 0}},
  "safety": {"formats": ["safetensors"], "trust_remote_code": false, "requires_consent": "voice_clone",
             "watermark_outputs": true},
  "media": {"screenshots": ["<url>"], "demo": "<mp4-url>", "sample_audio": "<url>"},
  "maintenance": {"upstream_status": "active", "last_checked": "2026-12-24", "verification": "V"}
}
```

### Reviews and media without servers

The whole storefront can be static:

- **Catalog and ratings** are served from GitHub Pages or a CDN and cached offline.
- **Screenshots, demo MP4s and audio samples** live in GitHub Releases or a public HF dataset repo.
- **Reviews** use one GitHub Discussion per model, embedded with **giscus**, which needs no backend ([giscus](https://github.com/giscus/giscus)). A scheduled GitHub Action parses structured review templates into a committed `ratings.json`, so clients never call the GitHub API.
- **Opt-in "worked on my GPU" reports** go through GitHub Issue forms and are aggregated the same way into measured VRAM and speed. This is how verdict overrides improve over time.

The trade-offs: reviewers need a GitHub account, which limits volume and allows brigading, and there is no known local-AI app precedent for this pattern.

### Security

Allow only **safetensors and GGUF** by default. Refuse pickle formats (`.bin`, `.pt`, `.ckpt`) unless the catalog marks the file as reviewed.

- Kaspersky counted over 7,500 malicious pickle detections on HF from January to November 2026 ([SC World](https://www.scworld.com/brief/security-researchers-identify-malicious-ai-models-on-hugging-face)).
- PickleScan had three zero-day bypass CVEs in December 2025, while safetensors passed an independent audit ([CSA](https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/05/CSA_research_note_malicious-ai-model-repositories-attack-surface_20260510-csa-styled.pdf)).

Never enable `trust_remote_code` except for reviewed code pinned to a commit and vendored into the recipe. Run workers with `HF_HUB_OFFLINE=1` so code cannot change after review.

Isolation on Windows comes from three things: Job Objects with memory limits, optional per-executable firewall egress blocks (the one feature that needs admin, offered as an opt-in "Strict offline mode"), and the curated, pinned ComfyUI node set. Custom nodes are the largest third-party code surface. Full sandboxing of CUDA workloads on Windows is impractical, so **the curated catalog is the primary security control**. This is the key contrast with Pinokio's unvetted scripts.

## Licensing and safety: link, label, gate and watermark

**Linking instead of redistributing is the right legal posture, but it is not a shield.** When the user downloads directly from HF under their own account, AI Store does not "Distribute" the weights. That avoids duties such as the Llama license's Notice file and "Built with Meta Llama 3" display ([Llama 3 license](https://developer.meta.com/ai/llama3/license/)), and FLUX's distribution terms. Mirroring weights would trigger those duties and could breach non-redistributable licenses.

The model licenses still bind users. Three examples:

- **XTTS-v2** is non-commercial for the model *and its outputs*, and Coqui no longer exists to sell a commercial license ([XTTS-v2 LICENSE](https://huggingface.co/coqui/XTTS-v2/commits/v2.0.3/LICENSE.txt)).
- **F5-TTS** has MIT code but CC-BY-NC weights.
- **FLUX.1-dev** is non-commercial, with conflicting readings on whether outputs may be sold ([FLUX.1-dev card](https://huggingface.co/black-forest-labs/FLUX.1-dev)).

A free, non-commercial app is compatible with all of these. Its users may not be, which is why surfacing the terms is mandatory.

The store therefore needs four license features:

1. Separate **code** and **weights** license fields. The biggest trap in voice is that "code license ≠ weights license" ([Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)).
2. A three-state badge: Commercial OK / Commercial with conditions (showing the actual cap: Stability <$1M, FLUX Kommunity <$5M, LTX <$10M, Higgs 100k users, IndexTTS 100M MAU) / Personal & research only.
3. Click-through acceptance of the upstream license and acceptable-use policy at install, plus a third-party notices screen.
4. Region gating based on a **self-declared country at setup**, since the app is offline. Tencent's HunyuanVideo, Hunyuan3D 2.1 and FramePack-by-inheritance exclude the EU, UK and South Korea ([vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)). MiniMax models are left out entirely.

The disclaimer should state that AI Store is not affiliated with model authors, that models are provided by third parties under their own licenses, that the user is responsible for lawful use, and that there is no warranty. Disclaimers reduce liability but do not remove it for features built specifically for cloning voices or animating faces. That is an inference from the research, not legal advice; get local counsel.

**Synthetic-media law now applies to the features AI Store would ship:**

- **EU:** AI Act Article 50(2) requires providers to mark synthetic content in a machine-readable way, and 50(4) requires deployers to disclose deepfakes. Both have applied since 2 August 2026. Systems already on the market had until 2 December 2026 ([Orrick](https://www.orrick.com/en/Insights/2026/08/EU-AI-Act-Transparency-OBLIGATIONS-for-AI-Generated-Content-Article-50)). The voluntary Code of Practice offers an optional EU icon ([European Commission](https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content)).
- **India:** the IT Amendment Rules 2026 (in force 20 February 2026) require prominent labels and metadata on "synthetically generated information", and user declarations from intermediaries that enable its creation ([Bar & Bench](https://www.barandbench.com/news/law-policy/centre-amends-it-rules-to-regulate-ai-generated-content-takedown-timelines-reduced)).
- **US:** the TAKE IT DOWN Act criminalizes publishing non-consensual intimate deepfakes ([recordinglaw](https://www.recordinglaw.com/us-laws/deepfake-laws/federal-deepfake-bills/)). Tennessee's ELVIS Act protects voice and likeness. The NO FAKES Act cleared Senate Judiciary in June 2026 but is not law ([Holland & Knight](https://hklaw.com/en/insights/publications/2026/06/senate-judiciary-committee-advances-legislation-to-protect-name)).

Whether a free offline tool counts as a "provider" or an "intermediary" is debatable. The safer design is to build marking in by default.

The resulting safety requirements:

- **Voice consent gate.** Before any clone, the target speaker records a generated consent phrase, following HF's voice-consent-gate pattern ([HF blog](https://huggingface.co/blog/voice-consent-gate)). A signed local consent record is kept, and self-attestation is allowed for one's own voice.
- **No-go list.** Cloning of known public figures and political candidates is blocked or flagged, as ElevenLabs does ([ElevenLabs](https://elevenlabs.io/docs/help-center/legal/what-are-no-go-voices)).
- **Watermarks on by default.** Inaudible or invisible watermarks plus C2PA/metadata labels on every voice, face and video output, with a visible "AI-generated" label option.
- **No NSFW face-swap pipelines.**
- **Exclusion rule.** No catalog entries whose primary purpose is impersonation or intimate imagery. 404 Media found around 5,000 non-consensual models of real people re-uploaded to HF, so uploader-side enforcement cannot be relied on ([404 Media](https://404media.co/hugging-face-is-hosting-5-000-nonconsensual-ai-models-of-real-people)).

For the app's own code, Apache-2.0 or MIT keeps it compatible with the MIT and Apache projects worth borrowing from (Pinokio, Jan, LocalAI, Lemonade). GPL-3.0 ComfyUI and AGPL tools must be **installed and launched as separate processes, never linked or copied**. That is generally treated as mere aggregation, but have it reviewed.

The research did not cover three things that need checking before launch: Hugging Face's Terms of Service on third-party apps downloading for users (common practice suggests this is tolerated), the Gemma and TranslateGemma flow-down terms, and OpenRAIL behavioral-use flow-down.

## Roadmap: a Python-free MVP in four months, the full vision in about a year

The schedule below is my estimate for one experienced full-time developer. A team of three should roughly halve the calendar time. The sequencing principle is to **ship the native-runtime 60% first**, then add Python recipes, then ComfyUI. Windows dependency pain grows in exactly that order.

| Phase | Window (solo) | Scope | Done when (milestone) |
|---|---|---|---|
| **0. Foundations** | Weeks 0–4 | Catalog repo with JSON Schema and CI (fills sizes/hashes from HF, signs `catalog.json`). Hardware probe CLI (DXGI + NVML + CPU flags + RAM/disk → tier JSON). 40 manifests. Verdict function. | Probe reports correct VRAM on 5+ real machines, including one over 4 GB that WMI misreads. CI rejects an unsigned or downgraded catalog. |
| **1. MVP: "Store + four screens"** | Months 1–4 | Tauri shell with browse/search, tier, license and region filters. Model page with screenshots, demo video and giscus reviews. Downloads with resume, sha256 and HF token in Credential Manager. Supervisor + Job Objects. Runtimes: llama-server (CUDA/Vulkan/CPU), stable-diffusion.cpp, whisper.cpp/sherpa-onnx, ONNX Runtime. UI templates: chat, image generation, transcribe (+ SRT export), speak (Kokoro/Piper preset voices), plus one-shot utilities (BiRefNet, ESRGAN). ~40 models. | On a fresh Windows 11 Balanced PC: ≤2 prompts, no UAC, first chat reply in under 10 minutes, first image in under 15. Zero Python installed. |
| **2. Voice Studio v1, pipelines v1, MCP v1** | Months 4–7 | uv + managed Python; recipes `transformers-cu130`, `diffusers-cu130` and pyannote, with a torch self-check and auto-repair. Qwen3-TTS/VoxCPM2 cloning behind the consent gate, watermark and C2PA. Diarization, separation, ACE-Step music. Linear pipeline engine with VRAM scheduler and JSON format. Template pipelines: dubbing (no lip-sync), audiobook, podcast, doc→RAG. MCP server (stdio + localhost HTTP, tasks). ~90 models. | A 3-minute English video dubbed to Spanish on an 8 GB card, unattended. Claude Desktop or another MCP client runs `transcribe` and `run_pipeline`. A voice clone cannot run without a consent record. |
| **3. Creative studio** | Months 7–11 | Headless ComfyUI with a pinned node set, and/or WanGP. Wan 2.2, FramePack, SeedVR2, RIFE. MuseTalk/LatentSync lip-sync. 3D: TripoSR, Hunyuan3D-2mini, TRELLIS v1, UniRig, with a GLB viewer and decimation. Node editor (React Flow/Svelte Flow). Natural-language planner with grammar-constrained output and approval. ~150 models. Community "worked on my GPU" reports. | The planner turns "story → narrated video" into a valid graph that runs on High tier. A prop goes from text to GLB on 8 GB. 150 manifests pass CI, each P/U entry re-verified or removed. |
| **4. Scale and community** | Month 12+ | AMD/Intel PyTorch paths as they mature; macOS (MLX, unified-memory tiers) and Linux. Community manifest PRs with CODEOWNERS review, following Pinokio's "frozen repo" vetting. Measured-verdict overrides from telemetry. OpenAI-compatible endpoints for TTS and images. Max-tier 3D/motion (TRELLIS.2 once Windows wheels exist, HY-Motion). Localization. | A monthly catalog refresh ships via CI alone, without an app update. Measured VRAM data covers the 50 most-installed models. |

The most important scoping decision for a solo developer: **do not write per-model code.** A model whose runtime and UI template already exist should take under an hour to add, because it is a manifest plus media. If a model needs new code, it waits for a later phase.

## Risks and open questions

| Risk | Why it is serious | Mitigation |
|---|---|---|
| Windows dependency hell for 3D, video and lip-sync | TRELLIS.2 is verified on Linux only. triton-windows was archived. MuseTalk has mmcv/mmpose install pain. UniRig needs flash-attn and spconv ([cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026); [triton-windows](https://github.com/woct0rdho/triton-windows)) | Prebuilt-wheel-only recipes; defer Linux-first models; prefer the ComfyUI/WanGP packaging the community already maintains |
| Catalog rot | Image leaders changed three times in three months. Chatterbox is retired. VibeVoice 7B was withdrawn ([local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)) | Monthly CI refresh, `maintenance.upstream_status` field, "unmaintained" badges, pinned revisions |
| Wrong VRAM verdicts | Sources disagree by 2–4× (FLUX 3 Klein, FLUX.2 klein 4B, LTX-2.5 at 12 vs 32 GB, SeedVR2) | Conservative formula plus measured overrides; community reports; "runs slowly" as a first-class verdict |
| Legal exposure from Voice Studio | Disclaimers do not neutralize purpose-built cloning; EU, India and US regimes are live | Consent gate, no-go list, default watermark and C2PA, no NSFW face pipelines, legal review before Phase 2 ships |
| License misclassification | Many licenses are P/U; code and weights licenses diverge; disputed cases (LatentSync, IndexTTS-2, Depth Anything 3) | Separate fields; "?" badge blocks the commercial-safe filter; human review of every entry |
| Solo-developer burnout and scope | 157 models × 8 runtimes × Windows variance | Templates and recipes only; phase gates; cut models rather than write custom code |
| Download friction | Xet stalls; gated repos need HF accounts; per-IP limits | HTTP fallback, resume, deep links to accept pages, static metadata |
| Planner reliability on small models | Small LLMs struggle with multi-step structured planning | Grammar-constrained output, a template library, mandatory human confirmation |
| Supply-chain attacks | Pickle malware, remote code, custom nodes | safetensors/GGUF-only, pinned revisions, vendored code, signed catalog |

Several questions remain open:

- **Region and display policy.** Region gating relies on self-declaration. Is that enough, and should NC models be visible by default or behind a "personal projects" filter? I recommend visible with badges, because the brief asks for warnings rather than exclusion.
- **Legal status under Article 50.** Is AI Store a "provider" under EU Article 50 even though it only orchestrates third-party models?
- **ComfyUI dependency.** Does depending on ComfyUI (GPL, fast-moving, and now Comfy-Desktop rather than the archived Desktop repo) create more maintenance than WanGP or per-model recipes would?
- **Hugging Face policy.** What do the HF Terms of Service say about apps downloading on a user's behalf? This was not verified.
- **MCP Tasks support.** Which desktop MCP clients actually poll Tasks?
- **Code-signing funding.** How will a free project pay for a code-signing certificate so SmartScreen and antivirus do not block an unsigned installer? This is an inference about common Windows distribution friction; the research did not cover it.

## Conclusion

The durable asset in AI Store is not the app shell or the inference. llama.cpp, stable-diffusion.cpp and ComfyUI already handle inference better than a small team could. The asset is the **curated, signed, measured catalog**: per-model license truth (code vs weights, caps, regions), verified repo revisions and hashes, real VRAM and speed numbers by GPU, and reusable recipes. Every competitor leaves that layer thin, and it compounds. Each community hardware report makes the verdicts more accurate, and each recipe makes the next model nearly free to add. The project should therefore be designed so that adding a model is a pull request, not a release.

Voice Studio is both the most differentiated feature and the only part that creates real legal exposure. That argues for building its safety machinery (consent records, watermarking, C2PA, no-go lists) as pipeline-level policy that the UI, the node editor and the MCP server all inherit, rather than as UI checkboxes. Done that way, the same rules that keep a user from cloning a stranger's voice also keep an external AI agent from doing it over MCP. Combined with commercially safe defaults and explicit non-commercial labels, that positions AI Store as the trustworthy option in a space where the closest alternative still warns that its scripts "can run anything".

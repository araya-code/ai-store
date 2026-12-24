# Voice Studio: Open-Weight Voice & Audio Models for Fully Offline Consumer PCs (as of Dec 2026)

Research date: 2026-12-24. Verification legend used throughout:
- **[V]** = verified this session against a primary page (HF card / GitHub / paper) or a dated, license-checked secondary source.
- **[S]** = reported by a secondary aggregator/blog only; plausible but not checked on the HF card.
- **[K]** = from researcher's prior knowledge (cutoff mid-2026); HF URL given but NOT re-opened this session. The report writer should treat [K] items as "verify before shipping".
- **[?]** = name surfaced in late-2026 aggregator tables but I could not confirm it exists as a downloadable HF repo. Do not ship without checking.

Tier key: **Eco** = CPU or <=4 GB VRAM; **Balanced** = 6-8 GB; **High** = 12-16 GB; **Max** = 24 GB+.

---

## Q1. Which models are current leaders as of December 2026, and what is the full catalog (repo, task, languages, license, VRAM, CPU, runtime, tier)?

### Takeaway
By late 2026 the open-weight leaders are: for ASR, NVIDIA Parakeet TDT 0.6B v2/v3 (speed), Qwen3-ASR, Canary-Qwen/Canary-1B-v2, Voxtral and newer entries (IBM Granite Speech, Cohere Transcribe) near the top of the Open ASR Leaderboard, with Whisper large-v3/turbo still the 99-language default but no longer top on WER. For TTS, the commercially safe leaders are Qwen3-TTS (Apache-2.0, 10 langs, 3 s cloning), VoxCPM2 (Apache-2.0, 30 langs, CPU via GGUF), Fun-CosyVoice3, Step-Audio-EditX, Kokoro-82M (CPU), Chatterbox (MIT, 23 langs, now unmaintained); the highest-Elo open models (Breeze TTS 2, Fish S2 Pro, Voxtral TTS, Higgs Audio V3) are non-commercial or not truly downloadable. For music, ACE-Step 1.5 (MIT, <4 GB) is the practical pick; LeVo 2 sounds best but is research-only.

### Cited Findings

#### Leaderboard context
- Krisp's open-weight voice tracker (updated Dec 21, 2026) lists STT WER/RTFx: Qwen3-ASR 1.7B 6.15% / RTFx 836; Qwen3-ASR 0.6B 7.07% / 750; Parakeet TDT 0.6B v2 6.93% / 6,148; Parakeet TDT 0.6B v3 7.04% / 6,322; Canary 1B v2 8.43% / 1,854; Whisper large-v3 8.24% / 471; Whisper large-v3-turbo 8.75% / 809; Voxtral Mini 4B Realtime 2602 4.48% streaming WER — [Krisp tracker](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker)
- Different aggregators give different WER numbers for the same models (e.g., Parakeet v2 6.05, v3 6.32, canary-qwen-2.5b 5.63, Whisper large-v3 7.16 in one table; 7.44 in another); the official HF Open ASR Leaderboard was not reachable directly — [MarkTechPost Jul 2026](https://www.marktechpost.com/2026/07/23/best-open-speech-recognition-asr-models-in-2026-wer-languages-latency-and-license-compared/); [local-ai-zone Oct 2026](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); contradicted by [Krisp tracker](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker)
- Aggregators claim IBM Granite Speech 4.1 2B (5.33% avg WER) and Cohere Transcribe 03-2026 (~5.42%) led an earlier 2026 snapshot; later "ARK-ASR-3B" (4.76) and "Cohere Transcribe 2" (4.97, Dec 2026) are claimed but some of these entries do not appear on the official board **[?]** — [benchmarkalmanac](https://www.benchmarkalmanac.com/benchmarks/open-asr-leaderboard/); [getwspr blog](https://getwspr.com/blog/best-speech-to-text-models-2026.html)
- Whisper Large v3 Turbo is described as the most-downloaded ASR model on HF despite trailing on WER — [pinggy](https://pinggy.io/blog/best_open_source_self_hosted_speech_to_text_models/) [S]
- TTS arena Elo (late Aug 2026 snapshot): Breeze TTS 2 1,215 (research/non-commercial); Fish Audio S2 Pro 1,125 (non-commercial); Step Audio EditX 1,102 (Apache-2.0); Voxtral TTS 1,082 (CC BY-NC 4.0); NVIDIA Magpie-Multilingual 357M 1,066; Kokoro 82M 1,060; Maya1 1,045 (Apache-2.0); Higgs Audio V3 1,042 (research, non-commercial); Chatterbox 1,020 (MIT); Zonos-v0.1 1,000; VibeVoice 7B 969 — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html) [S]
- Krisp (Dec 2026) lists Ant Group Ming-3.0-tts (0.5B) at 1,174 Elo, Gradium Phonon (13.3M, CC-BY-NC) 1,104, Kokoro 1,060, Magpie 1,060; cloning WER/SIM for Higgs TTS 3, VoxCPM2 (72.72 SIM), Fun-CosyVoice3 0.5B RL, ZONOS3-Mini, Chatterbox — [Krisp tracker](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker). Ming-3.0-tts, Phonon, Higgs TTS 3, ZONOS3-Mini repo IDs not verified **[?]**
- Krisp explicitly excludes Xiaomi MiMo-V2.5-TTS, Fish Audio S2 Pro, Fish Audio Drama 3 and Mistral Voxtral TTS as lacking downloadable weights or being hosted-only — [Krisp tracker](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker). (Note: this conflicts with local-ai-zone listing Fish S2 Pro and Voxtral TTS as open weights with NC licenses; treat both as unavailable/unshippable for a commercial store.)
- Chatterbox is described as "retired research since August 2026, with no updates"; outputs are watermarked — [Voiceen license check, 23 Dec 2026](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)
- VibeVoice: local-ai-zone says the 7B was "withdrawn (was MIT); treat copies as unlicensed" — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); Voiceen lists `microsoft/VibeVoice-1.5B` as MIT but Microsoft states research/development only — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)
- Qwen3-TTS: Apache-2.0 for tokenizers and models; Base models do 3-second cloning; `Qwen/Qwen3-TTS-12Hz-1.7B-Base` is 4.54 GB and `Qwen/Qwen3-TTS-12Hz-0.6B-Base` 2.52 GB on HF; also `-CustomVoice` variants — [Simon Willison, Jan 22 2026](https://simonwillison.net/2026/Jan/22/qwen3-tts); [HF card](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base/blob/main/README.md); [GitHub QwenLM/Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS). VRAM estimates conflict (0.6B: 2-6 GB; 1.7B: 3-8 GB) — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); [Medium guide](https://medium.com/@zh.milo/qwen3-tts-the-complete-2026-guide-to-open-source-voice-cloning-and-ai-speech-generation-1a2efca05cd6)
- Music: ACE-Step 1.5 (`ACE-Music/Ace-Step1.5` per source) MIT code+weights, commercial use of outputs granted, <4 GB VRAM (XL variant >=12 GB with offload); LeVo 2 (`lglg666/SongGeneration-v2-large`) best quality but Tencent academic/research-only license, 10/22/28 GB tiers, up to 4:30 songs; DiffRhythm 2 (`ASLP-lab/DiffRhythm2`) Apache-2.0; YuE v1 Apache-2.0, ~12x slower than realtime on RTX 4090; HeartMuLa Apache-2.0 since Jan 2026; Khala/Shao weights CC BY-NC 4.0; Muse trained on synthetic Suno V5 output (ToS caveat) — [it-jim, updated Dec 7 2026](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)
- ACE-Step v1 paper: ~188x faster than YuE and ~1.5x faster than DiffRhythm — [arXiv 2506.00045](https://arxiv.org/pdf/2506.00045); ACE-Step 1.5 paper — [arXiv 2602.00744](https://arxiv.org/pdf/2602.00744)
- Stable Audio Open 1.0: Stability AI Community License — free commercial use under $1M annual revenue; outputs may not train competing models — [Stability AI](https://stability.ai/news/stable-audio-open-research-paper); [HF mirror README](https://huggingface.co/AEmotionStudio/stable-audio-open-models/blob/main/README.md). Stable Audio 3 (small/medium, flow matching, instrumental + SFX) described in a May 2026 paper; license not confirmed — [arXiv 2605.17991](https://arxiv.org/html/2605.17991) [?]
- TangoFlux is non-commercial, research-only (UK data copyright exemption) — [HF LICENSE](https://huggingface.co/declare-lab/TangoFlux/blob/main/LICENSE.md). Sony "Woosh" SFX foundation model released Apr 2026 with weights; license not confirmed — [Sony AI](https://ai.sony/publications/woosh-a-sound-effects-foundation-model) [?]
- Seed-VC: zero-shot VC from 1-30 s reference, no training; authors report it beats OpenVoice and CosyVoice on similarity/WER; vs RVCv2, Seed-VC wins similarity but RVC often wins audio quality (DNSMOS) — [Seed-VC EVAL.md](https://raw.githubusercontent.com/Plachtaa/seed-vc/51383ef/EVAL.md); [arXiv 2411.09943](https://arxiv.org/html/2411.09943v1). No 2026-specific VC comparison found.
- Separation: Mel-Band/BS-RoFormer variants dominate the community MVSEP vocal leaderboard, ahead of Demucs — [arXiv 2510.25745](https://arxiv.org/html/2510.25745v1); Kimberley Jensen's Mel-Band vocal model is the common default; python-audio-separator supplies checkpoints — [PyPI melband-roformer-infer](https://pypi.org/project/melband-roformer-infer/); HF checkpoint collection lists BS-RoFormer vocals ~13.0 SDR vs Mel-Band ~11.4 SDR (different setups) — [AEmotionStudio/roformer-models](https://huggingface.co/AEmotionStudio/roformer-models/blob/main/README.md)
- Lip-sync: MuseTalk (MIT code+weights, 30+ fps on V100, 256x256 face region; v1.5 released) — [sync.so](https://sync.so/blog/what-is-musetalk); LatentSync 1.5 needs 8 GB, 1.6 needs 18 GB (512 px) — [GitHub bytedance/LatentSync](https://github.com/bytedance/LatentSync); LatentSync license disputed: Apache-2.0 per sync.so vs OpenRAIL++ on the 1.5 HF card — [sync.so](https://sync.so/blog/what-is-latentsync); [LTX blog](https://ltx.io/blog/open-source-lip-sync-models)
- Speech-to-speech translation (streaming): Kyutai Hibiki 2B (FR->EN, 35.5 ASR-BLEU) and Hibiki-Zero 3B; Meta SeamlessStreaming 33.8 ASR-BLEU — [Krisp tracker](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker)

#### Catalog (40 entries)

Columns: Repo | Task | Langs | License / commercial | VRAM / RAM | CPU | Runtime | Tier | Status/Source

**A. Speech-to-text (ASR)**

| # | HF repo ID | Task | Languages | License / commercial | VRAM/RAM | CPU? | Runtime | Tier | Source / status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `openai/whisper-large-v3-turbo` | ASR (+X->EN translate in large-v3, not turbo) | ~99 | MIT / yes | ~6 GB fp16 (PyTorch); ~2-3 GB int8 CT2 | Yes (slow; OK via whisper.cpp/CT2 int8) | PyTorch, CTranslate2, whisper.cpp, ONNX, sherpa-onnx | Eco (CPU int8) / Balanced | WER 8.75 RTFx 809 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker); license [K] [HF](https://huggingface.co/openai/whisper-large-v3-turbo) |
| 2 | `openai/whisper-large-v3` | ASR + speech translation to EN | ~99 | MIT / yes | ~10 GB stock PyTorch | Slow | PyTorch, CT2, whisper.cpp | Balanced/High | ~10 GB [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html) |
| 3 | `Systran/faster-whisper-large-v3` (and turbo CT2 conversions) | ASR (faster-whisper) | ~99 | MIT / yes | int8 on CUDA, ~3-5 GB | Yes (int8) | CTranslate2 | Eco/Balanced | CT2 int8 [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); repo ID [K] |
| 4 | `distil-whisper/distil-large-v3.5` | ASR, English-only, ~1.5x+ faster | EN | MIT / yes | ~2-4 GB | Yes | PyTorch, CT2, ONNX | Eco | [K] [HF](https://huggingface.co/distil-whisper/distil-large-v3.5) |
| 5 | `nvidia/parakeet-tdt-0.6b-v3` | ASR w/ timestamps, punct. | 25 European | CC-BY-4.0 / yes (attribution) | ~2-3 GB | Yes via ONNX/sherpa-onnx int8 | NeMo (PyTorch), ONNX, sherpa-onnx | Eco | RTFx ~3,333-6,322 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker); 25 langs [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); license [K] |
| 6 | `nvidia/parakeet-tdt-0.6b-v2` | ASR | EN | CC-BY-4.0 / yes | ~2-3 GB | Yes (ONNX) | NeMo, ONNX, sherpa-onnx | Eco | WER 6.93 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker); license [K] |
| 7 | `nvidia/canary-1b-v2` | ASR + speech translation (EN<->24 langs) | 25 European | CC-BY-4.0 / yes | ~4-6 GB | Slow | NeMo | Balanced | WER 8.43 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker); license [K] |
| 8 | `nvidia/canary-qwen-2.5b` | ASR (SALM, EN) | EN | CC-BY-4.0 / yes | ~6-8 GB | No | NeMo | Balanced | WER ~5.63 [MarkTechPost](https://www.marktechpost.com/2026/07/23/best-open-speech-recognition-asr-models-in-2026-wer-languages-latency-and-license-compared/); license [K] |
| 9 | `Qwen/Qwen3-ASR-1.7B` / `Qwen/Qwen3-ASR-0.6B` | ASR (strong Mandarin + multilingual) | multilingual (ZH-first) | Apache-2.0 expected [K] | ~2-5 GB | 0.6B maybe | PyTorch / vLLM | Eco (0.6B) / Balanced (1.7B) | WER 6.15/7.07 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker); repo ID & license [K]/[?] |
| 10 | `mistralai/Voxtral-Mini-3B-2507` (also Voxtral Mini 4B Realtime 2602) | ASR + audio Q&A (audio LLM) | 8+ | Apache-2.0 [K] | ~9.5 GB | No | PyTorch, vLLM | High | 9.5 GB, WER 7.05 [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); Realtime 4.48% streaming WER [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker) |
| 11 | `UsefulSensors/moonshine-base` / `-tiny` (Moonshine v2 streaming variants) | Low-latency ASR / dictation | EN (non-EN models restricted >$1M revenue) | MIT for EN [K]; non-EN community license | <1 GB; 27M-245M params | Yes (Raspberry Pi class) | ONNX, sherpa-onnx, PyTorch | Eco | WER 9.99 (base), 12.65 (tiny), streaming-medium 6.66 [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html) |
| 12 | IBM Granite Speech (`ibm-granite/granite-speech-*`), Cohere Transcribe | ASR (top WER early 2026) | multilingual | Apache-2.0 likely [K] | 2B-8B | No | PyTorch | Balanced/High | Leaderboard claims [benchmarkalmanac](https://www.benchmarkalmanac.com/benchmarks/open-asr-leaderboard/) **[?] repo IDs unverified** |

**B. Speaker diarization / VAD**

| # | HF repo ID | Task | Langs | License / commercial | VRAM/RAM | CPU? | Runtime | Tier | Source |
|---|---|---|---|---|---|---|---|---|---|
| 13 | `pyannote/speaker-diarization-community-1` | Diarization (pyannote.audio 4.x) | language-agnostic | CC-BY-4.0 / yes w/ attribution; **GATED** | runs on CPU by default; GPU optional | Yes | PyTorch (pyannote.audio 4.x) | Eco | [HF card](https://huggingface.co/pyannote/speaker-diarization-community-1) [V] |
| 14 | `pyannote/speaker-diarization-3.1` (+ `pyannote/segmentation-3.0`) | Diarization (older, pyannote 3.x) | agnostic | MIT; **GATED** [K] | ~1-2 GB | Yes | PyTorch; segmentation model also in sherpa-onnx | Eco | [K] |
| 15 | Silero VAD v5 (`snakers4/silero-vad` on GitHub; ONNX) | VAD | agnostic | MIT [K] | tiny | Yes | ONNX | Eco | F1 95.95% [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker) |

**C. Text-to-speech (incl. zero-shot cloning)**

| # | HF repo ID | Task | Languages | License / commercial | VRAM/RAM | CPU? | Runtime | Tier | Source |
|---|---|---|---|---|---|---|---|---|---|
| 16 | `hexgrad/Kokoro-82M` (ONNX: `onnx-community/Kokoro-82M-v1.0-ONNX` [K]) | TTS, fixed voice bank, no cloning | EN + several (JA, ZH, ES, FR, HI, IT, PT [K]) | Apache-2.0 / yes | 0 GB GPU; ~2 GB RAM | **Yes** | PyTorch (`kokoro`), ONNX, sherpa-onnx [K] | Eco | Elo 1,060 [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); license [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 17 | Piper voices (`rhasspy/piper-voices` [K]); code `OHF-Voice/piper1-gpl` | Fast VITS TTS | 30+ [K] | Code GPL-3.0 (old repo MIT); **per-voice licenses** — only voices on Piper's commercial list | <100 MB per voice | **Yes** (real-time on Pi) | ONNX, sherpa-onnx | Eco | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 18 | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` / `-0.6B-Base` / `-1.7B-CustomVoice` | TTS, 3 s cloning, streaming, voice design | 10 | Apache-2.0 / yes | 0.6B ~2-6 GB; 1.7B ~3-8 GB (conflicting) | No (practically) | PyTorch | Eco (0.6B) / Balanced (1.7B) | [V] [HF](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base/blob/main/README.md); [Willison](https://simonwillison.net/2026/Jan/22/qwen3-tts) |
| 19 | `openbmb/VoxCPM2` | TTS + cloning, 48 kHz | 30 | Apache-2.0 / yes (card bans impersonation, asks AI labeling) | ~4 GB RAM on CPU (GGUF) | **Yes** (llama.cpp-omni GGUF) | PyTorch, GGUF/llama.cpp-omni | Eco/Balanced | [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 20 | `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` | TTS + cloning, bi-streaming | multilingual (ZH/EN/JA/KO + dialects [K]) | Apache-2.0 / yes | ~4-6 GB [K] | Slow | PyTorch | Balanced | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); WER 1.01 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker) |
| 21 | `stepfun-ai/Step-Audio-EditX` [K repo ID] | TTS + emotion/style editing | ZH/EN + dialects [K] | Apache-2.0 / yes | ~6 GB min, ~8 GB typical | No | PyTorch | Balanced | Elo 1,102; best <30 s clips; upstream quiet since Apr 2026 [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html) |
| 22 | `ResembleAI/chatterbox` (+ multilingual) | TTS + cloning + emotion exaggeration | 23 | MIT / yes; watermarked; unmaintained since Aug 2026 | ~3-4 GB | Slow | PyTorch | Eco/Balanced | [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 23 | `IndexTeam/IndexTTS-2` | TTS + cloning, emotion & **duration control** (good for dubbing) | ZH/EN | bilibili Model Use License / yes below 100M MAU / RMB 1B revenue | ~8 GB+ [K] | No | PyTorch | Balanced/High | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 24 | `bosonai/higgs-audio-v2-generation-3B-base` | Expressive TTS, multi-speaker dialogue | multilingual | Boson Community License / yes < 100k annual active users + "Built with Higgs Materials" notice | ~16-24 GB [K] | No | PyTorch, vLLM | High/Max | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); [assemblyai](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| 25 | `microsoft/VibeVoice-1.5B` | Long-form multi-speaker podcast TTS (up to 4 speakers, ~90 min [K]) | EN, ZH | MIT, but MS says research only; 7B withdrawn | ~7-8 GB (1.5B) [K] | No | PyTorch | Balanced | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html) |
| 26 | `nari-labs/Dia-1.6B-0626`, `nari-labs/Dia2-2B` | Dialogue TTS with [S1]/[S2] tags, nonverbals | EN | Apache-2.0 (card says research/education) | ~5-10 GB [K] | No | PyTorch | Balanced | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 27 | `sesame/csm-1b` | Conversational speech (context-aware) | EN | Apache-2.0, **GATED**; card says research | ~4-6 GB [K] | No | PyTorch (also in HF transformers) | Balanced | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 28 | `kyutai/tts-1.6b-en_fr` | Streaming TTS, long-form | EN, FR | Weights CC-BY-4.0 (attribution) / yes | ~4-6 GB [K] | No (Rust/MLX paths exist [K]) | PyTorch, Rust (moshi) | Balanced | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 29 | `canopylabs/orpheus-3b-0.1-ft` | Emotive LLM-TTS (tags like <laugh>) | EN (+ multilingual research variants) | Apache-2.0, **GATED** (Llama-based) | ~6-8 GB fp16; GGUF smaller | GGUF via llama.cpp + SNAC decoder | PyTorch, vLLM, GGUF | Balanced | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 30 | `Zyphra/Zonos-v0.1-transformer` | TTS + cloning, 44 kHz | multilingual | Apache-2.0 / yes | 6 GB | No | PyTorch | Balanced | [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 31 | `neuphonic/neutts-air` | On-device cloning TTS (0.5B) | EN | Apache-2.0, **GATED**, watermarked | CPU-class | **Yes** (GGUF [K]) | PyTorch, GGUF | Eco | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 32 | `SWivid/F5-TTS` | Flow-matching cloning TTS | EN/ZH (+ community fine-tunes) | Code MIT, **weights CC-BY-NC-4.0 / NO** | ~3-6 GB [K] | Slow | PyTorch | Eco/Balanced (non-commercial only) | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 33 | `coqui/XTTS-v2` | Cloning TTS (dubbing workhorse) | 17 | **Coqui Public Model License / NO** (Coqui defunct, no commercial license obtainable) | ~4-6 GB | Slow | PyTorch (coqui-tts fork) | Eco/Balanced (non-commercial only) | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 34 | `fishaudio/openaudio-s1-mini` | Cloning TTS w/ emotion markers | multilingual | **CC-BY-NC-SA-4.0 / NO** | ~4-6 GB [K] | No | PyTorch | Balanced (NC only) | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |
| 35 | StyleTTS 2 (`yl4579/StyleTTS2-LibriTTS` [K]) | Single/multi-speaker TTS | EN | Code MIT; weights no license file, must disclose synthetic speech; phonemizer dep GPL | ~2 GB | Yes (slow) | PyTorch | Eco | [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh) |

Also seen (not given full rows): `parler-tts/parler-tts-mini-v1.1` (Apache-2.0, prompt-described voices), `myshell-ai/MeloTTS-English` (MIT, CPU-capable), `SparkAudio/Spark-TTS-0.5B` (weights CC-BY-NC-SA, NO), `OuteAI/Llama-OuteTTS-1.0-1B` (CC-BY-NC-SA + Llama, NO), `suno/bark` (MIT but card says research) — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); Maya1 (Apache-2.0, voice design from text, Elo 1,045), NVIDIA Magpie-Multilingual 357M (9 langs, NVIDIA Open Model License) — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html) [repo IDs unverified].

**D. Voice cloning / voice conversion (speech-to-speech timbre transfer)**

| # | HF repo ID | Task | Langs | License | VRAM | CPU? | Runtime | Tier | Source |
|---|---|---|---|---|---|---|---|---|---|
| 36 | `Plachta/Seed-VC` (GitHub Plachtaa/seed-vc) | Zero-shot VC + singing VC, 1-30 s reference, real-time mode | agnostic | GPL-3.0 code [K] (copyleft: matters if bundled) | ~4-6 GB [K] | Slow | PyTorch | Balanced | [EVAL.md](https://raw.githubusercontent.com/Plachtaa/seed-vc/51383ef/EVAL.md); [arXiv](https://arxiv.org/html/2411.09943v1) |
| 37 | RVC v2 base (`lj1995/VoiceConversionWebUI`) + per-voice .pth models | Trained-per-voice VC / singing; best DNSMOS | agnostic | MIT [K]; user-trained voices have their own rights issues | ~4 GB inference; training 6-8 GB | Yes (slow) | PyTorch, ONNX export | Eco/Balanced | Quality vs Seed-VC [EVAL.md](https://raw.githubusercontent.com/Plachtaa/seed-vc/51383ef/EVAL.md); repo [K] |
| 38 | `myshell-ai/OpenVoiceV2` | Tone-color converter (applies reference timbre to any base TTS) | EN, ES, FR, ZH, JA, KO (base TTS via MeloTTS) [K] | MIT [K] | ~2-4 GB | Yes | PyTorch | Eco | Used in dubbing pipeline [tommybook](https://github.com/tommybook/video-dubbing-pipeline); outperformed by Seed-VC [arXiv](https://arxiv.org/html/2411.09943v1) |

**E. Speech translation / dubbing components**

| # | HF repo ID | Task | Langs | License | VRAM | CPU? | Runtime | Tier | Source |
|---|---|---|---|---|---|---|---|---|---|
| 39 | `facebook/seamless-m4t-v2-large` | Speech->speech/text translation, ASR, TTS | ~100 in (speech out ~36) [K] | **CC-BY-NC-4.0 / NO** [K] | ~10-12 GB [K] | Slow | PyTorch (transformers) | High | [K]; SeamlessStreaming 33.8 ASR-BLEU [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker) |
| 40 | `facebook/nllb-200-distilled-600M` / `-1.3B` | Text MT for dubbing chains | 200 | **CC-BY-NC-4.0 / NO** [K] | 2-6 GB; CT2 int8 on CPU | Yes (CT2) | PyTorch, CTranslate2 | Eco | NLLB in dubbing chain [voice-dub-ai](https://github.com/khalequzzamanlikhon/voice-dub-ai-dubbing); license [K] |
| 41 | Commercial-safe MT alternatives: `facebook/m2m100_418M` (MIT [K]), `google/madlad400-3b-mt` (Apache-2.0 [K]), `Helsinki-NLP/opus-mt-*` (Apache/CC-BY [K]), or a local LLM (Qwen3/Gemma via llama.cpp) | Text MT | 100-400 | permissive [K] | 1-8 GB | Yes | CT2, llama.cpp | Eco/Balanced | M2M100 + Ollama used by pyVideoTrans [localaimaster](https://localaimaster.com/blog/local-ai-video-dubbing); LLM translation via Ollama/llama.cpp [Root1V](https://github.com/Root1V/ai-video-dubbing-pipeline) |
| 42 | `kyutai/hibiki-2b-pytorch-bf16` [K] (+ Hibiki-Zero 3B) | Streaming speech->speech translation preserving voice | FR->EN (Zero: more) | CC-BY-4.0 [K] | ~8-16 GB [K] | No | PyTorch, MLX | High | ASR-BLEU 35.5 [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker) |

**F. Music generation**

| # | HF repo ID | Task | Langs | License | VRAM | CPU? | Runtime | Tier | Source |
|---|---|---|---|---|---|---|---|---|---|
| 43 | `ACE-Music/Ace-Step1.5` (per source; earlier `ACE-Step/ACE-Step-v1-3.5B`) | Text+lyrics -> full song, remix, LoRA | multilingual lyrics [K] | MIT (1.5) / Apache-2.0 (v1) / yes incl. outputs | <4 GB (XL >=12 GB w/ offload) | No | PyTorch | Eco (1.5) / High (XL) | [it-jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/) |
| 44 | `ASLP-lab/DiffRhythm2` | Full-song generation, block flow matching | ZH/EN [K] | Apache-2.0 / yes | ~8 GB [K] | No | PyTorch | Balanced | [it-jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/); [arXiv 2510.22950](https://arxiv.org/html/2510.22950v3) |
| 45 | `m-a-p/YuE-s1-7B-anneal-en-cot` (+ s2-1B) [K] | Lyrics->song, ~5 min, vocal+accompaniment tracks | EN/ZH/JA/KO [K] | Apache-2.0 / yes (credit encouraged) | 24 GB+ practical [K]; ~12x slower than realtime on 4090 | No | PyTorch | Max | [it-jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/) |
| 46 | `lglg666/SongGeneration-v2-large` (LeVo 2) | Song generation, best open quality | — | Tencent academic/research only / **NO** | 10/22/28 GB | No | PyTorch | High/Max (NC only) | [it-jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/) |
| 47 | `facebook/musicgen-small` / `-medium` / `-melody` / `-large` | Instrumental music from text (+melody) | EN prompts | Code MIT, **weights CC-BY-NC-4.0 / NO** [K] | small ~2-4 GB, large ~16 GB [K] | small yes (slow) | PyTorch (audiocraft/transformers) | Eco-High | [K] |
| 48 | `stabilityai/stable-audio-open-1.0` (+ `stable-audio-open-small` [K]) | Samples, loops, SFX up to ~47 s | EN prompts | Stability Community License: commercial OK < $1M revenue; **GATED** [K] | ~6-8 GB (small: CPU/mobile [K]) | small yes | PyTorch (stable-audio-tools, diffusers) | Balanced (small: Eco) | [Stability](https://stability.ai/news/stable-audio-open-research-paper) |

**G. Sound effects**

| # | HF repo ID | Task | License | VRAM | Tier | Source |
|---|---|---|---|---|---|---|
| 49 | `declare-lab/TangoFlux` | Text->SFX, fast flow matching | **Non-commercial research only** | ~6-8 GB [K] | Balanced (NC) | [HF LICENSE](https://huggingface.co/declare-lab/TangoFlux/blob/main/LICENSE.md) |
| 50 | `cvssp/audioldm2` | Text->audio/SFX/music | CC-BY-NC-SA-4.0 [K] / NO | ~6-8 GB [K] | Balanced (NC) | [K] |
| 51 | `hkchengrex/MMAudio` [K] | Video->audio (Foley synced to video) | Code MIT; weights license unconfirmed | ~6-10 GB [K] | Balanced/High | No license info found this session [?] |
| 52 | Sony Woosh, Stable Audio 3 | 2026 SFX/instrumental open-weight families | unconfirmed | unconfirmed | ? | [Sony](https://ai.sony/publications/woosh-a-sound-effects-foundation-model); [arXiv](https://arxiv.org/html/2605.17991) [?] |

**H. Source separation / denoise / enhancement**

| # | Repo | Task | License | VRAM / CPU | Runtime | Tier | Source |
|---|---|---|---|---|---|---|---|
| 53 | Mel-Band RoFormer (Kimberley Jensen) / BS-RoFormer checkpoints via `python-audio-separator` (UVR model zoo; HF e.g. `KimberleyJSN/melbandroformer` [K]) | Vocal/instrumental stems (SOTA vocals) | checkpoint licenses vary / often unstated [?] | ~4-8 GB GPU; CPU slow but works | PyTorch, some ONNX (MDX-Net) | Eco(CPU)/Balanced | [arXiv 2510.25745](https://arxiv.org/html/2510.25745v1); [PyPI](https://pypi.org/project/melband-roformer-infer/); [HF](https://huggingface.co/AEmotionStudio/roformer-models/blob/main/README.md) |
| 54 | Demucs v4 `htdemucs` / `htdemucs_ft` (facebookresearch/demucs; weights hosted on Meta CDN, HF mirrors only) | 4-stem separation (drums/bass/other/vocals) | MIT [K] | ~3-7 GB; CPU OK | PyTorch, ONNX ports | Eco | Architecture [arXiv 2410.20773](https://arxiv.org/pdf/2410.20773); license/hosting [K] |
| 55 | DeepFilterNet3 (Rikorose/DeepFilterNet) | Real-time speech denoise, 48 kHz | MIT/Apache-2.0 dual [K] | CPU real-time | Rust/ONNX/PyTorch | Eco | [K] — note weights ship via GitHub, not HF |
| 56 | `ResembleAI/resemble-enhance` [K] | Speech denoise + bandwidth enhancement | MIT [K] | ~2-4 GB | PyTorch | Eco | [K] |

**I. Lip-sync (audio-driven)**

| # | Repo | Task | License | VRAM | Tier | Source |
|---|---|---|---|---|---|---|
| 57 | `TMElyralab/MuseTalk` (v1.5) | Real-time lip-sync, 256x256 face region | MIT code + weights / yes | ~4-6 GB [K]; 30+ fps on V100 | Balanced | [sync.so](https://sync.so/blog/what-is-musetalk) |
| 58 | `ByteDance/LatentSync-1.6` (and 1.5) | Diffusion lip-sync, 512 px (1.6) | Disputed: Apache-2.0 vs OpenRAIL++ | 1.5: 8 GB; 1.6: 18 GB | Balanced (1.5) / Max-ish High (1.6) | [GitHub](https://github.com/bytedance/LatentSync); [LTX](https://ltx.io/blog/open-source-lip-sync-models) |

### Inferences
- A sensible Voice Studio "default per tier":
  - **Eco (CPU/<=4 GB):** faster-whisper turbo int8 or Parakeet v3 via sherpa-onnx (ASR); Moonshine for live dictation; pyannote community-1 (diarization, CPU); Kokoro-82M or Piper (TTS, no cloning); VoxCPM2 GGUF or Qwen3-TTS-0.6B (cloning); OpenVoiceV2 (VC); Demucs/DeepFilterNet (cleanup); ACE-Step 1.5 (music, <4 GB); NLLB-600M/M2M100 CT2 (MT).
  - **Balanced (6-8 GB):** Qwen3-TTS-1.7B, Step-Audio-EditX, Fun-CosyVoice3, Chatterbox, Zonos, Orpheus, VibeVoice-1.5B, Dia; Seed-VC; Stable Audio Open; MuseTalk / LatentSync 1.5.
  - **High (12-16 GB):** Voxtral Mini, SeamlessM4T v2, IndexTTS-2 comfortable, ACE-Step XL, Hibiki, MusicGen-large.
  - **Max (24 GB+):** Higgs Audio v2 (3B base + audio tokenizer, practical at 24 GB), YuE 7B, LeVo 2 full tier, LatentSync 1.6 (18 GB) with headroom.
- The Elo top of TTS arenas is increasingly occupied by non-commercial or hosted-only models; a commercial store should lead with Qwen3-TTS, VoxCPM2, CosyVoice3, Step-Audio-EditX, Kokoro, and Chatterbox.
- Parakeet's ~6,000 RTFx means ASR is never the bottleneck on any tier with a GPU; the language coverage (25 EU langs) is the constraint, so Whisper turbo stays as the "any language" fallback.

### Gaps
- Could not load the official HF Open ASR Leaderboard or TTS Arena pages directly; scores above come from aggregators that disagree with each other.
- Could not confirm HF repo IDs or licenses for: Ming-3.0-tts, Breeze TTS 2, Gradium Phonon, Higgs Audio V3 / Higgs TTS 3, ZONOS3-Mini, Granite Speech 4.1, Cohere Transcribe, ARK-ASR, Qwen3-ASR exact repo, Stable Audio 3, Sony Woosh, MMAudio weights, YuE2, Kyutai Pocket TTS.
- VRAM numbers marked [K] are estimates from prior knowledge, not measured this session.
- No 2026-dated comparison of voice conversion models found; Seed-VC vs RVC data is from the Seed-VC authors (2024-25).
- Exact current HF repo ID for ACE-Step 1.5 (`ACE-Music/Ace-Step1.5` per it-jim vs. the `ACE-Step/` org used for v1) should be checked.

---

## Q2. Which models are gated on Hugging Face and need a token / terms acceptance?

### Takeaway
Gating is common for diarization and several TTS/music models; the store must handle HF tokens and click-through acceptance once, then cache weights locally (pyannote explicitly documents fully offline loading from a local clone).

### Cited Findings
- `pyannote/speaker-diarization-community-1` is gated: users must log in, agree to share HF info, and use an access token; offline use = git-lfs clone, then `Pipeline.from_pretrained(<local path>)`, "no internet connection needed after that"; compatible with pyannote.audio 4.x; runs on CPU by default — [HF card](https://huggingface.co/pyannote/speaker-diarization-community-1)
- `pyannote/speaker-diarization-precision-2` is a hosted pyannoteAI model requiring an API key — **not offline**; it beats community-1 on all listed benchmarks — [HF card](https://huggingface.co/pyannote/speaker-diarization-community-1)
- Gated downloads also noted for: Orpheus 3B (`canopylabs/orpheus-3b-0.1-ft`), Sesame CSM-1B (`sesame/csm-1b`), NeuTTS Air (`neuphonic/neutts-air`) — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)
- From prior knowledge [K]: `pyannote/speaker-diarization-3.1` and `pyannote/segmentation-3.0` are gated; `stabilityai/stable-audio-open-1.0` is gated (license acceptance); some NVIDIA NeMo models and Llama-derived models may require acceptance.

### Inferences
- For a store, the cleanest approach is: (a) prompt the user once for their HF token and deep-link the "accept conditions" page per gated repo, or (b) where the license permits redistribution (e.g., CC-BY-4.0 pyannote community-1, Apache-2.0 Orpheus/CSM), mirror the weights in the store's own HF org with license + attribution preserved. Gating is an access-control choice by the uploader, not always a license restriction, but redistributing gated content should be checked against each card's terms.

### Gaps
- Did not individually verify gating status on every repo in the catalog; only pyannote community-1 was confirmed on the card this session.

---

## Q3. What are proven offline pipelines for (a) dubbing (transcribe -> translate -> re-voice, preserving voice), (b) multi-voice audiobooks, (c) podcast generation?

### Takeaway
Dubbing has a well-trodden fully-local shape: separate vocals -> ASR with word timestamps (WhisperX/faster-whisper/Parakeet) -> diarize (pyannote) -> translate (local LLM or MT) -> per-speaker zero-shot clone TTS with duration control (IndexTTS-2, VoxCPM2, F5/XTTS for NC) -> time-stretch/align -> remix with background -> optional lip-sync (MuseTalk/LatentSync). pyVideoTrans is the most mature turnkey reference. Audiobooks and podcasts use LLM-scripted dialogue fed to multi-speaker TTS (VibeVoice, Dia, Higgs Audio v2, Kokoro voice bank).

### Cited Findings
- pyVideoTrans: faster-whisper / WhisperX / Parakeet ASR, Ollama or M2M100 translation, built-in local voice cloning via F5-TTS since v4.04, per-speaker voices, Windows prebuilt .exe; repo pushed Aug 4, 2026 — [localaimaster](https://localaimaster.com/blog/local-ai-video-dubbing); [opensourcealternatives](https://www.opensourcealternatives.to/item/pyvideotrans)
- VoiceStudio (AGPL-3.0 desktop app): pyannote + WhisperX diarization, offline after first download — [opensourcealternatives](https://www.opensourcealternatives.to/item/voicestudio)
- Root1V pipeline: Whisper + pyannote diarization + LLM context-aware translation (Ollama/llama.cpp) + per-speaker cloning with IndexTTS-2.5 (native duration control), 100% local — [GitHub Root1V](https://github.com/Root1V/ai-video-dubbing-pipeline)
- karup pipeline: Whisper/WhisperX alignment, vocal/background separation first, VoxCPM2 cloning, optional LatentSync lip-sync (uses Google translation — swap for local MT to be fully offline) — [GitHub karup](https://github.com/karup/video-dubbing-translator)
- Whisper -> NLLB -> XTTS-v2 cloning -> time alignment -> remux (EN->ES/DE tested) — [GitHub voice-dub-ai](https://github.com/khalequzzamanlikhon/voice-dub-ai-dubbing) (provenance unclear)
- aiDubStudio: Whisper + local Ollama translator + XTTS-v2 + subtitle review GUI, fully offline — [GitHub aiDubStudio](https://github.com/EbkDrcn/aiDubStudio)
- WhisperX + MT + OpenVoice cloning (RU->EN), no separation/time-stretch — [GitHub tommybook](https://github.com/tommybook/video-dubbing-pipeline)
- Single-model alternative: Kyutai Hibiki (FR->EN streaming S2ST with voice transfer) and SeamlessStreaming — [Krisp tracker](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker)
- Meetings: Moonshine streaming-medium + WhisperX for diarization — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)
- Narration without GPU: Kokoro 82M; cloned narrator commercial: Chatterbox; cloned narrator non-commercial: Voxtral TTS — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)
- Dialogue/expressive: Orpheus and Dia recommended — [pinggy](https://pinggy.io/blog/best_open_source_self_hosted_text_to_speech_models/) [S]; Higgs Audio v2 and VibeVoice designed for multi-speaker long-form [K]

### Inferences
- **Recommended commercial-safe dubbing chain for the store:** Mel-Band RoFormer (separate vocals/BGM) -> faster-whisper large-v3-turbo or Parakeet v3 (word timestamps) -> pyannote community-1 (speakers) -> local LLM (Qwen3/Gemma GGUF) or MADLAD/M2M100 for translation (avoid NLLB/Seamless for commercial) -> Qwen3-TTS-Base / VoxCPM2 / IndexTTS-2 cloning per speaker from that speaker's isolated clips -> rubberband/ffmpeg atempo to fit segment durations -> remix BGM -> MuseTalk (MIT) for optional lip-sync. Eco tier can run this all on CPU except lip-sync, slowly; Balanced (8 GB) runs it comfortably by loading models sequentially.
- **Audiobook:** LLM (or rules) assigns speaker tags per quote -> Kokoro voice bank (Eco, CPU, many preset voices) or Qwen3-TTS CustomVoice/VoiceDesign (Balanced) for distinct characters -> concatenate with loudness normalization. Chunk text to <30 s segments for models that degrade on long clips (Step-Audio-EditX noted).
- **Podcast:** LLM writes two-host script -> VibeVoice-1.5B (long-form, up to 4 speakers, research-only caveat) or Dia/Dia2 (Apache-2.0, [S1]/[S2] tags) or Higgs Audio v2 (High/Max tier, user-count cap) -> optional music bed from ACE-Step / Stable Audio Open.
- Voice cloning in a store needs a consent step; several model cards (VoxCPM2, Orpheus, Qwen3-TTS fine-tunes) explicitly prohibit impersonation without consent.

### Gaps
- No independent quality benchmark comparing end-to-end dubbing pipelines was found; GitHub projects were not code-reviewed or tested.
- No data on how well cloned voices survive cross-lingual dubbing per TTS model (speaker similarity across languages).

---

## Q4. Licensing pitfalls (CC-BY-NC, Coqui CPML, etc.)

### Takeaway
The single biggest pitfall is that code license != weights license: many "MIT/Apache" projects ship non-commercial weights (F5-TTS, Spark-TTS, OuteTTS, MusicGen, Fish S1-mini). Second, several permissive-license models have cards saying "research only" (VibeVoice, Dia, CSM, Bark). Third, usage caps (Higgs 100k AAU, IndexTTS 100M MAU, Stability $1M, NeuTTS $5M, Fish $500k) and attribution notices must be surfaced in the store UI.

### Cited Findings
- **Non-commercial weights:** F5-TTS (MIT code, CC-BY-NC-4.0 weights; trained on Emilia); Coqui XTTS-v2 (Coqui Public Model License); Spark-TTS 0.5B (relicensed from Apache to CC-BY-NC-SA due to training data); OuteTTS 1.0 1B (CC-BY-NC-SA + Llama license); OpenAudio S1-mini (CC-BY-NC-SA-4.0) — [Voiceen, checked 18 Dec 2026](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)
- **Research-only/NC per other sources:** Breeze TTS 2, Fish S2 Pro, Higgs Audio V3 (research NC), Voxtral TTS (CC BY-NC 4.0), Gradium Phonon (CC-BY-NC) — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html); [Krisp](https://voice-ai-newsletter.krisp.ai/p/open-weight-voice-models-tracker); TangoFlux NC — [HF](https://huggingface.co/declare-lab/TangoFlux/blob/main/LICENSE.md); LeVo 2 academic only; Khala/Shao CC BY-NC 4.0 — [it-jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)
- **License permits but card discourages:** VibeVoice-1.5B (MIT, "research and development only"); Dia/Dia2 (Apache-2.0, card says research/education); Sesame CSM-1B; Bark (README vs card conflict) — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh). VibeVoice 7B withdrawn; "treat copies as unlicensed" — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)
- **Caps / conditions:** Higgs Audio v2 — Boson Community License, permission needed above 100,000 annual active users, "Built with Higgs Materials licensed from Boson AI" notice; IndexTTS-2 — bilibili license, not allowed above 100M MAU or RMB 1B revenue; NeuTTS non-Air models — below USD 5M revenue; Fish Audio code — revenue cap USD 500k, excludes hosted TTS services — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); [chimitdorzhi Higgs](https://chimitdorzhi.tech/en/ii-modeli/higgs-audio/). Stable Audio Open — commercial OK under $1M revenue, outputs can't train competing models — [Stability](https://stability.ai/news/stable-audio-open-research-paper)
- **Attribution:** Kyutai TTS weights CC-BY-4.0 require attribution — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); pyannote community-1 CC-BY-4.0 — [HF](https://huggingface.co/pyannote/speaker-diarization-community-1)
- **Copyleft/per-asset:** Piper is now GPL-3.0 (`OHF-Voice/piper1-gpl`) and grants no license over voices — only voices on Piper's commercial-use list are safe; StyleTTS 2 inference needs a GPL package (phonemizer/espeak) and requires disclosing synthetic speech — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh)
- **Unmaintained:** Chatterbox described as retired since Aug 2026 (MIT still valid; outputs watermarked) — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); Step-Audio-EditX upstream quiet since Apr 2026 — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)
- **Training-data contamination:** Muse music model trained on synthetic Suno V5 output (Suno ToS caveat) — [it-jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)
- **Disputed licenses:** IndexTTS-2 (Apache claim vs bilibili license — bilibili better supported) — [Voiceen](https://dev.to/voiceen/which-open-source-tts-models-can-you-use-commercially-36oh); [vibevoice.info (claims Apache)](https://vibevoice.info/indextts2); LatentSync (Apache-2.0 vs OpenRAIL++) — [LTX](https://ltx.io/blog/open-source-lip-sync-models); [sync.so](https://sync.so/blog/what-is-latentsync)
- "The headline and the licence file can disagree. Check the weights licence before shipping." — [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)
- Prior knowledge [K]: Meta MusicGen/AudioGen weights CC-BY-NC-4.0; SeamlessM4T v2 and NLLB-200 CC-BY-NC-4.0 (so the classic "Whisper + NLLB + TTS" chain is non-commercial on the MT leg); AudioLDM2 CC-BY-NC-SA; Moonshine non-English models under a community license with revenue threshold (also reported in [local-ai-zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)); Seed-VC GPL-3.0.

### Inferences
- The store should carry a per-model license badge with three states: **Commercial OK**, **Commercial w/ conditions** (cap / attribution / watermark), **Personal/Research only** — and should keep the code license and weights license as separate fields.
- For end users making content (not reselling the model), the relevant question is whether *outputs* can be used commercially; most NC licenses are read as covering outputs too, so badge NC models as "personal projects only".
- GPL/AGPL components (Piper 1.x GPL, Seed-VC GPL, VoiceStudio AGPL, espeak-ng GPL phonemizer) matter if the store bundles them into a proprietary app binary; running them as separate downloadable processes is a common mitigation (seek legal review).

### Gaps
- Did not re-verify MusicGen, Seamless, NLLB, AudioLDM2, Seed-VC, Demucs, DeepFilterNet license files this session ([K]).
- Mel-Band/BS-RoFormer community checkpoint licenses are frequently unstated; no authoritative source found.
- Not legal advice; Voiceen itself notes its table is the author's reading.

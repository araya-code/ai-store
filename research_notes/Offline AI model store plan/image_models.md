# Offline Open-Weight Image AI Models for Consumer PCs (catalog as of Dec 2026)

Scope: open-weight image models downloadable from Hugging Face that run fully offline on consumer PCs. The catalog covers text-to-image, editing, control and identity, inpainting, upscaling and restoration, background removal and segmentation, and depth. Tiers: **Eco** (CPU or <=4 GB VRAM), **Balanced** (6-8 GB), **High** (12-16 GB), **Max** (24 GB+).

**Verification legend.** [V] means verified this session from a cited source (Dec 2026). [U] means it comes from prior knowledge (cutoff mid-2026) and was NOT re-checked this session. Before shipping, confirm every [U] repo ID, license and gating status on the live model card. The research budget was about 16 tool calls, so most of the long tail (finetunes, upscalers, IP-Adapters) is [U].

---

## Q1. Which models lead each niche as of December 2026?

### Takeaway
The open-weight text-to-image leaderboard changed a lot in late 2026. On the Artificial Analysis (AA) open-weights board (Dec 7, 2026), Ming-Image-0.2-Design (MIT, 6B DiT) is #1 and MiniMax H3-Image (33B, server-only, region-restricted license) is #2. For consumer PCs, the realistic leaders are:
- **FLUX 3 Image Klein** (Oct 2026, 5.6B, free commercial use under $5M revenue, gated).
- **Qwen-Image-2.1** (Sep 2026, ~7B, non-commercial research license).
- **Z-Image-Turbo** (6B, Apache-2.0, fastest).
- **Qwen-Image-2512 and Qwen-Image-Edit-2511** (20B, Apache-2.0).
- **FLUX.2 [klein] 4B** (Apache-2.0).

Among pre-2026 models, FLUX.2 [dev] (32B) is still strong but is non-commercial and too heavy for most consumer GPUs. For utility tasks, BiRefNet (MIT) leads commercially safe background removal and SAM 3 leads promptable segmentation (gated). Depth Anything 3 Small/Base (Apache) or V2-Small (Apache) are the safe depth picks.

### Cited Findings

**Text-to-image leaderboard (AA open-weights, read Dec 7, 2026)**
- Elo rankings: Ming-Image-0.2-Design 1094 (#1, released Nov 25, 2026); H3-Image 1066 (#2); Qwen-Image-2.1 1047 (#3-5); FLUX 3 Image Klein 1038 (#3-5); Fibo 2.0 1038 (#3-5); Ideogram 4.0 Quality 1024 (#6); FLUX.2 [dev] 1000 (#8, anchor) — [gpuwerk, Dec 2026](https://gpuwerk.com/blog/local-image-generation-models/)
- Further down: Cosmos3-Super 986; HiDream-O1-Image 978; Z-Image-Turbo 936 (#20); HunyuanImage 3.0 932 (#21); FLUX.2 [klein] 9B 931 (#22); ERNIE-Image Turbo 914 (#23); FLUX.2 [klein] 4B 839 (#30). SD 3.5 Large is 83rd of 84 on Arena (938) — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- The Nov 29 Arena update still named Qwen-Image-2.1 the best open model, but it did not list Ming or H3-Image. The sources therefore disagree on the overall #1, and the ranking should be treated as unsettled — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- Mid-2026 sources called HiDream-O1-Image (8B, MIT) the #1 open-weight model at that time. It has since been overtaken — [web search summary of thundercompute/others](https://www.thundercompute.com/blog/best-open-source-image-generation-models)

**Text-to-image models: VRAM and licenses (gpuwerk)**
- **Ming-Image-0.2-Design** (`inclusionAI/Ming-Image-0.2-Design`): MIT. Needs 31.8 GB at BF16 (12.3 GB diffusion + 19.5 GB int8 encoder) or 19.0 GB with int8 (6.2 GB + 12.8 GB w4a8 encoder). Comfy-Org single-file weights exist. No consumer timings published — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **H3-Image** (`MiniMaxAI/minimax-h3-image`): 135 GB at BF16, server-only. Not licensed in the US, EU, UK or South Korea without a separate license — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/); [thundercompute](https://www.thundercompute.com/blog/best-open-source-image-generation-models)
- **Qwen-Image-2.1** (`Qwen/Qwen-Image-2.1`, ~7B, Sep 20, 2026): Qwen Research License, **non-commercial**. Peak 19.73 GB at BF16 on an RTX 5090. Thundercompute says 16 GB at INT8. Supports editing with up to 10 reference images — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/); [thundercompute](https://www.thundercompute.com/blog/best-open-source-image-generation-models)
- **Qwen-Image-2512** (`Qwen/Qwen-Image-2512`, 20B, Dec 31, 2025): Apache-2.0. 57.44 GB at BF16 or 29.81 GB at FP8 (both including the encoder) — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **Z-Image-Turbo** (`Tongyi-MAI/Z-Image-Turbo`, 6B, Nov 2025): Apache-2.0. 20.35 GB at BF16 or 7.99 GB at NVFP4 — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- Z-Image-Turbo GGUF builds: `moonbox-dev/Z-Image-Turbo-GGUF` (Q4_K_M 4.98 GB, Q6_K 5.91 GB, Q8_0 7.22 GB, BF16 12.31 GB), `leejet/Z-Image-Turbo-GGUF` (for stable-diffusion.cpp) and `jayn7/Z-Image-Turbo-GGUF`. Unsloth's GGUFs reportedly range from 3.64 GB (Q2_K) to 12.3 GB (BF16) — [HF moonbox-dev](https://huggingface.co/moonbox-dev/Z-Image-Turbo-GGUF); [HF leejet](https://huggingface.co/leejet/Z-Image-Turbo-GGUF); [alphasignal](https://alphasignal.ai/news/unsloth-shrinks-alibaba-s-z-image-turbo-to-3-64-gb-for-consumer-gpus)

**FLUX 3 Image Klein** (`black-forest-labs/flux-3-image-klein`) — [HF card](https://huggingface.co/black-forest-labs/flux-3-image-klein)
- 5.6B transformer plus a Qwen3-VL-4B encoder. Does text-to-image, instruction editing, up to 10 reference images and bounding-box layout.
- Distilled version runs 16 steps with no guidance. The "Klein Base" version runs 50 steps.
- License: FLUX Kommunity License v1.0. Outputs may be used commercially by users under US$5M revenue. This is **not** blanket permission to redistribute or fine-tune commercially. The repo is **gated**.
- VRAM per the card: ~31 GB BF16, 26 GB FP8, 25 GB NVFP4 on a B200 with the upsampler off. The card recommends a 9B prompt upsampler (`flux-3-image-klein-pup`), which adds ~28 GB.
- Runs in Diffusers (ModularPipeline, from GitHub main) and ComfyUI.
- gpuwerk measured 14.16 GB with NVFP4 in ComfyUI. Thundercompute says ~8 GB at INT8. These figures conflict with the card — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/); [thundercompute](https://www.thundercompute.com/blog/best-open-source-image-generation-models)

**FLUX.2 family**
- FLUX.2 [klein] 4B (`black-forest-labs/FLUX.2-klein-4B`, plus `-base-4B`): Apache-2.0, commercial use OK. Its card says ~13 GB VRAM; another source says ~8 GB. 15.79 GB at BF16 including the encoder (Jan 15, 2026) — [HF](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B); [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- FLUX.2 [klein] 9B: FLUX Non-Commercial License. ~29 GB per its card (RTX 4090 and up). NVFP4 repo: `black-forest-labs/FLUX.2-klein-9b-nvfp4` — [HF](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-nvfp4)
- FLUX.2 [dev] (`black-forest-labs/FLUX.2-dev`, 32B plus a Mistral Small 3.1 encoder): non-commercial license, though outputs may be used commercially. Over 80 GB at BF16, ~20 GB with 4-bit NF4, 53.49 GB FP8-mixed, 33.32 GB NVFP4 — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)

**Other 2026 open models**
- Commercially usable: ERNIE-Image (`baidu/ERNIE-Image`, 8B, Apache-2.0), HiDream-O1-Image (`HiDream-ai/HiDream-O1-Image`, 8B, MIT, no VAE) and GLM-Image (`zai-org/GLM-Image`, MIT).
- Not commercially usable: Fibo 2.0 (`briaai/Fibo-2.0-dev`, CC BY-NC 4.0, gated), Ideogram 4.0 (`ideogram-ai/ideogram-4-nf4`, non-commercial), Krea 2 (`krea/Krea-2-Raw`, community license with unconfirmed thresholds) and Cosmos3-Super (64B, OpenMDW, needs 8x H100).
- Sources: [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/); [thundercompute](https://www.thundercompute.com/blog/best-open-source-image-generation-models)

**Image editing (AA editing board, open weights)**
- Elo: H3-Image 1130; Fibo 2.0 1088; Qwen-Image-2.1 1084; FLUX 3 Image Klein 1063; FLUX.2 [dev] Turbo 1011; FLUX.2 [klein] 9B 1009; FLUX.2 [dev] 1000; FLUX.2 [klein] 4B 935. The best closed model (MAI-Image-2.7) scores 1220 — [Artificial Analysis](https://artificialanalysis.ai/image/leaderboard/editing?open-weights=true)
- Qwen-Image-Edit-2511 (Apache-2.0): Elo 1165 on one AA snapshot, and 4th of open-source models on Arena (Sep 21, 2026). Step1X-Edit-v1p2 scores 1089 (Apache-2.0; 49.8 GB default, 34 GB FP8, 18 GB FP8 with offload). The original Step1X-Edit scores 847. These snapshots conflict with the AA page above — [web search summary: AA/Arena/builderai](https://builderai.tools/blog/ai-image-editing-flux-kontext-qwen-image-edit-step1x); [Arena](https://arena.ai/leaderboard/image-edit?license=open-source)

**ControlNet and face identity**
- `InstantX/Qwen-Image-ControlNet-Union`: Apache-2.0. Supports canny, soft edge, depth and pose — [HF](https://huggingface.co/InstantX/Qwen-Image-ControlNet-Union/blob/main/README.md)
- The Qwen-Image 2.1 Turbo ControlNet-Union is under the Qwen Research License, which does not allow commercial use — [DiffusionBear licenses](https://www.diffusionbear.com/licenses.html)
- InstantID: the code is Apache-2.0 and it supports SDXL only. However, the InsightFace face models it downloads, and its released checkpoints, are non-commercial research only. PuLID (Apache-2.0, has a mature FLUX build) also uses InsightFace, so the same restriction may apply — [aiofm](https://aiofm.info/en/guides/pulid-vs-instantid-vs-faceid); [iimagined PuLID](https://iimagined.ai/blog/pulid-flux)

**Background removal**
- `ZhengPeng7/BiRefNet`: MIT, commercial use OK — [Bria blog](https://bria.ai/blog/self-hostable-background-removal-model-licenses)
- `briaai/RMBG-2.0`: CC BY-NC 4.0. Commercial use needs a Bria agreement or their API (~$0.018/image) — [HF RMBG-2.0](https://huggingface.co/briaai/RMBG-2.0); [Bria blog](https://bria.ai/blog/best-hugging-face-background-remover-production)
- rembg's wrapper is MIT, but its default model is RMBG-2.0, so the weight license still applies — [Bria blog](https://bria.ai/blog/self-hostable-background-removal-model-licenses)

**Segmentation and depth**
- `facebook/sam3`: ~0.9B. **Gated**, license listed as "other" (SAM License). Supports text prompts with open vocabulary, point/box/mask prompts, and video tracking. Runs in Transformers (`Sam3Model`) or the official `sam3` package. No newer SAM version is mentioned — [HF sam3](https://huggingface.co/facebook/sam3)
- Depth Anything 3: DA3-Small and DA3-Base (0.12B) appear to be Apache-2.0. DA3-Large (0.35B), Giant (1.15B) and Nested-Giant-Large (1.40B) appear to be CC BY-NC 4.0. Some repackagers (e.g. `Comfy-Org/Depth-Anything-3`, DA3METRIC-LARGE mirrors) claim Apache, so the sources conflict. ONNX builds exist (`SpatialHub/depth-anything-3-onnx`) — [HF da3-nested](https://huggingface.co/depth-anything/DA3NESTED-GIANT-LARGE); [HF da3-small](https://huggingface.co/depth-anything/da3-small); [HF Comfy-Org DA3](https://huggingface.co/Comfy-Org/Depth-Anything-3/tree/main)

**stable-diffusion.cpp (runtime)**
- Text-to-image support: SD1.x/2.x/XL/Turbo, SD3/3.5, FLUX.1, FLUX.2 dev/klein, FLUX.3 Image Klein, Chroma/Chroma1-Radiance, Qwen Image/2.1, Z-Image, Ovis-Image, ERNIE-Image, Krea2, HiDream-O1-Image, Ideogram 4/4.6 dev, Ming-Image Design, PixArt, LongCat Image, MiniMax-H3-Image and others.
- Edit models: FLUX.1-Kontext-dev, Qwen Image Edit series, LongCat Image Edit and Fibo 2.0 Edit.
- Upscalers: ESRGAN, Kandinsky ImageSR and SeedVR2 (video).
- Extras: PhotoMaker, IP-Adapter (SD1.5/SDXL), ControlNet (SD1.5), LoRA and LCM.
- Backends: CPU (AVX/AVX2/AVX512), CUDA, Vulkan, Metal, OpenCL and SYCL. Formats: GGUF and safetensors. Latest news item: Ideogram 4.6 dev support on 2026-12-10.
- Source: [GitHub leejet/stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp)

### Catalog (compiled; [V] = verified this session, [U] = prior knowledge, re-check before shipping)

License shorthand: **C** = commercial use OK, **NC** = non-commercial, **Thr** = commercial use free only under a revenue threshold. Tiers assume the quantized variant where one is listed.

#### A. Text-to-image

| # | Model | HF repo (+quant variants) | License | VRAM / RAM | Runtime | Tier | Status |
|---|---|---|---|---|---|---|---|
| 1 | Z-Image-Turbo (6B, 8-9 steps) | `Tongyi-MAI/Z-Image-Turbo`; GGUF: `leejet/Z-Image-Turbo-GGUF`, `jayn7/Z-Image-Turbo-GGUF`, `unsloth/...` | Apache-2.0, **C** | ~20 GB BF16; ~8 GB NVFP4; Q4 GGUF ~5 GB | ComfyUI, diffusers, sd.cpp | Balanced (GGUF) / High | [V] |
| 2 | FLUX 3 Image Klein (5.6B + Qwen3-VL-4B) | `black-forest-labs/flux-3-image-klein` (FP8, NVFP4 in repo) | FLUX Kommunity, **Thr** <$5M; gated | 25-31 GB per card; ~14 GB NVFP4 (ComfyUI); ~8 GB INT8 (claimed) | diffusers (main), ComfyUI, sd.cpp | High / Max | [V] |
| 3 | FLUX.2 [klein] 4B | `black-forest-labs/FLUX.2-klein-4B`, `-base-4B`; FP8: `unsloth/FLUX.2-klein-4B-FP8` | Apache-2.0, **C** | ~13 GB (card); ~8 GB claimed | diffusers, ComfyUI, sd.cpp | Balanced / High | [V] |
| 4 | FLUX.2 [klein] 9B | `black-forest-labs/FLUX.2-klein-9B`, `-9b-nvfp4` | FLUX NC, **NC** | ~29 GB (card) | diffusers, ComfyUI, sd.cpp | Max | [V] |
| 5 | FLUX.2 [dev] (32B) | `black-forest-labs/FLUX.2-dev`; GGUF community (e.g. `city96/FLUX.2-dev-gguf` [U]) | FLUX dev NC (outputs usable commercially); gated [U] | >80 GB BF16; ~20 GB NF4; 33 GB NVFP4 | diffusers, ComfyUI, sd.cpp | Max (quantized only) | [V] / GGUF repo [U] |
| 6 | Qwen-Image-2512 (20B) | `Qwen/Qwen-Image-2512`; GGUF: `unsloth/Qwen-Image-2512-GGUF` [U]; Lightning LoRA `lightx2v/Qwen-Image-Lightning` [U] | Apache-2.0, **C** | 57 GB BF16; 30 GB FP8; Q4 GGUF ~12 GB [U] | diffusers, ComfyUI, sd.cpp | High (GGUF) / Max | [V] core |
| 7 | Qwen-Image-2.1 (~7B) | `Qwen/Qwen-Image-2.1` | Qwen Research, **NC** | ~20 GB BF16; ~16 GB INT8 | ComfyUI, sd.cpp | High / Max | [V] |
| 8 | Ming-Image-0.2-Design (6B) | `inclusionAI/Ming-Image-0.2-Design` | MIT, **C** | 31.8 GB BF16; 19 GB int8 | ComfyUI (Comfy-Org weights), sd.cpp | Max | [V] |
| 9 | HiDream-O1-Image (8B) | `HiDream-ai/HiDream-O1-Image` (also `-Dev-2604`) | MIT, **C** | not published | sd.cpp | High/Max (est.) | [V] (VRAM gap) |
| 10 | ERNIE-Image (8B, Turbo) | `baidu/ERNIE-Image` | Apache-2.0, **C** | not published | sd.cpp | High (est.) | [V] (VRAM gap) |
| 11 | GLM-Image | `zai-org/GLM-Image` | MIT, **C** | not published | — | ? | [V] name/license only |
| 12 | FLUX.1 [dev] (12B) | `black-forest-labs/FLUX.1-dev`; GGUF `city96/FLUX.1-dev-gguf`; NF4 `lllyasviel/flux1-dev-bnb-nf4`; FP8 `Comfy-Org/flux1-dev` | FLUX.1 dev NC, gated | ~24 GB BF16; ~12 GB FP8; Q4 GGUF ~7 GB | diffusers, ComfyUI, Forge, sd.cpp | Balanced (Q4) / High | [U] (sd.cpp support [V]) |
| 13 | FLUX.1 [schnell] (12B, 4-step) | `black-forest-labs/FLUX.1-schnell`; GGUF `city96/FLUX.1-schnell-gguf` | Apache-2.0, **C** | as FLUX.1-dev | diffusers, ComfyUI, sd.cpp | Balanced / High | [U] |
| 14 | SD 3.5 Large / Large Turbo / Medium | `stabilityai/stable-diffusion-3.5-large`, `-large-turbo`, `-medium`; GGUF `city96/stable-diffusion-3.5-large-gguf` [U] | SAI Community, **Thr** <$1M; gated [U] | Medium ~8 GB; Large ~18-24 GB, GGUF ~10 GB | diffusers, ComfyUI, sd.cpp | Balanced (Medium) / High | [V] license threshold; rest [U] |
| 15 | SDXL 1.0 base | `stabilityai/stable-diffusion-xl-base-1.0` | OpenRAIL++-M, **C** | ~8 GB fp16 (6 GB with offload) | everything incl. sd.cpp, ONNX/OpenVINO | Balanced | [U] |
| 16 | SDXL finetunes: Juggernaut XL, RealVisXL V5, Illustrious-XL, NoobAI-XL, Pony V6 | `RunDiffusion/Juggernaut-XL-v9`, `SG161222/RealVisXL_V5.0`, `OnomaAIResearch/Illustrious-xl-early-release-v0`, `Laxhar/noobai-XL-1.1` (Pony mostly on Civitai) | Mostly OpenRAIL++ derivatives; Illustrious/NoobAI/Pony have extra terms | ~8 GB | ComfyUI, Forge, sd.cpp | Balanced | [U] |
| 17 | SDXL-Turbo / SDXL-Lightning | `stabilityai/sdxl-turbo`, `ByteDance/SDXL-Lightning` | sdxl-turbo: SAI NC or community license [U]; Lightning: OpenRAIL++ [U] | ~8 GB; 1-4 steps | diffusers, sd.cpp, OpenVINO | Eco (CPU) / Balanced | [U] |
| 18 | SD 1.5 (+ LCM-LoRA, SDXS) | `stable-diffusion-v1-5/stable-diffusion-v1-5`, `latent-consistency/lcm-lora-sdv1-5`, `IDKiro/sdxs-512-0.9` | CreativeML OpenRAIL-M, **C** | ~2-4 GB; CPU-capable | everything; FastSD CPU (OpenVINO), sd.cpp | **Eco** | [U] (CPU timings [V]) |
| 19 | Chroma1-HD (8.9B, FLUX-schnell derivative) | `lodestones/Chroma1-HD` (+ `Chroma1-Radiance`) | Apache-2.0, **C** [U] | ~18 GB BF16; GGUF ~6-10 GB | ComfyUI, diffusers, sd.cpp | Balanced/High | [U] (sd.cpp support [V]) |
| 20 | HiDream-I1 Full/Dev/Fast (17B) | `HiDream-ai/HiDream-I1-Full` etc. | MIT (needs gated Llama-3.1-8B encoder) [U] | ~27 GB+; GGUF ~10-16 GB | diffusers, ComfyUI | Max | [U] (superseded by O1) |
| 21 | HunyuanImage 2.1 (17B) / 3.0 (80B MoE) | `tencent/HunyuanImage-2.1` [U]; `tencent/HunyuanImage-3.0(-Instruct)` [V] | Tencent Hunyuan Community; excludes EU/UK/S.Korea | 3.0 needs 3x 80 GB GPUs; 2.1 ~24 GB+ [U] | diffusers/own code | Max (2.1) / not consumer (3.0) | mixed |
| 22 | Lumina-Image 2.0 (2.6B) | `Alpha-VLLM/Lumina-Image-2.0` | Apache-2.0 [U] | ~12-14 GB [U] | diffusers, ComfyUI | High | [U] |
| 23 | Sana 1.6B / Sana-Sprint | `Efficient-Large-Model/Sana_1600M_1024px_diffusers`, `Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers` | NVIDIA license, **likely NC** [U] | ~4-8 GB; 4K capable; Sprint 1-4 steps | diffusers, ComfyUI | Eco/Balanced | [U] |
| 24 | PixArt-Sigma (0.6B) | `PixArt-alpha/PixArt-Sigma-XL-2-1024-MS` | OpenRAIL++ [U] | ~4-6 GB (T5 encoder dominates) | diffusers, ComfyUI, sd.cpp | Eco/Balanced | [U] |

#### B. Image editing / instruction editing

| # | Model | HF repo | License | VRAM | Runtime | Tier | Status |
|---|---|---|---|---|---|---|---|
| 25 | Qwen-Image-Edit-2511 (20B) | `Qwen/Qwen-Image-Edit-2511`; GGUF `QuantStack/Qwen-Image-Edit-2511-GGUF` / `unsloth/...` [U] | Apache-2.0, **C** | as Qwen-Image (30 GB FP8; GGUF ~12-14 GB) | diffusers, ComfyUI, sd.cpp | High (GGUF) / Max | license [V]; GGUF [U] |
| 26 | FLUX 3 Image Klein (edit mode) | see #2 | **Thr** | see #2 | | High/Max | [V] |
| 27 | FLUX.1 Kontext [dev] (12B) | `black-forest-labs/FLUX.1-Kontext-dev`; GGUF `QuantStack/FLUX.1-Kontext-dev-GGUF` [U] | FLUX.1 dev NC, gated [U] | ~24 GB BF16; GGUF ~7-12 GB | diffusers, ComfyUI, sd.cpp | Balanced/High | [U] (sd.cpp [V]) |
| 28 | Step1X-Edit v1.2 | `stepfun-ai/Step1X-Edit-v1p2` [U exact ID] | Apache-2.0, **C** | 49.8 GB; 34 GB FP8; 18 GB FP8 with offload | diffusers / own | Max | [V] specs |
| 29 | OmniGen2 | `OmniGen2/OmniGen2` | Apache-2.0 [U] | ~17 GB; offload lower [U] | diffusers, ComfyUI | High | [U] |
| 30 | LongCat-Image-Edit | `meituan-longcat/LongCat-Image-Edit` [U] | [U] | [U] | sd.cpp [V] | High (est.) | [U] |

#### C. Control, adapters, identity, consistent character

| # | Model | HF repo | License | Notes / tier | Status |
|---|---|---|---|---|---|
| 31 | Qwen-Image ControlNet Union | `InstantX/Qwen-Image-ControlNet-Union` | Apache-2.0, **C** | canny/soft-edge/depth/pose; High | [V] |
| 32 | SDXL ControlNet Union ProMax | `xinsir/controlnet-union-sdxl-1.0` | Apache-2.0 [U] | ~2.5 GB extra; Balanced | [U] |
| 33 | FLUX.1 ControlNet Union Pro 2.0 | `Shakker-Labs/FLUX.1-dev-ControlNet-Union-Pro-2.0` | inherits FLUX.1-dev NC [U] | High | [U] |
| 34 | SD1.5 ControlNets | `lllyasviel/ControlNet-v1-1` | OpenRAIL [U] | Eco; sd.cpp supports SD1.5 ControlNet [V] | mixed |
| 35 | IP-Adapter (SD1.5/SDXL) | `h94/IP-Adapter`; FaceID: `h94/IP-Adapter-FaceID` | Apache-2.0; FaceID depends on InsightFace (NC) [U] | Eco/Balanced; sd.cpp supports it [V] | mixed |
| 36 | InstantID (SDXL) | `InstantX/InstantID` | code Apache; InsightFace antelopev2 + checkpoints **NC** | Balanced/High | [V] license caveat |
| 37 | PuLID / PuLID-FLUX | `guozinan/PuLID` | Apache-2.0, but uses InsightFace (likely NC) | FLUX build High | [V] caveat |
| 38 | PhotoMaker V2 | `TencentARC/PhotoMaker-V2` | Apache-2.0 [U] | SDXL; sd.cpp supports PhotoMaker [V] | mixed |
| 39 | InfiniteYou (FLUX identity) | `ByteDance/InfiniteYou` | [U], possibly NC | High | **gap** |
| 40 | Subject/style consistency: USO, UNO, DreamO, ACE++ | `bytedance-research/USO`, `bytedance-research/UNO` etc. | [U] | FLUX-based, High | [U] |

#### D. Inpainting / outpainting

| # | Model | HF repo | License | Tier | Status |
|---|---|---|---|---|---|
| 41 | FLUX.1 Fill [dev] | `black-forest-labs/FLUX.1-Fill-dev` (GGUF community) | FLUX.1 dev NC, gated | High | [U] |
| 42 | SDXL inpainting | `diffusers/stable-diffusion-xl-1.0-inpainting-0.1` | OpenRAIL++ | Balanced | [U] |
| 43 | LaMa (object removal, fast) | `big-lama` via IOPaint (`Sanster/...`); ONNX ports exist | Apache-2.0 [U] | **Eco / CPU** | [U] |
| 44 | Editing models used as inpainters | Qwen-Image-Edit-2511, FLUX 3 Klein (localized edit) | see above | High/Max | [V] |

#### E. Upscaling / restoration

| # | Model | HF repo | License | Tier | Status |
|---|---|---|---|---|---|
| 45 | Real-ESRGAN x4plus / anime | `ai-forever/Real-ESRGAN` or xinntao release files | BSD-3 [U] | **Eco** (CPU ok, ONNX/ncnn-vulkan) | [U]; sd.cpp ESRGAN [V] |
| 46 | 4x-UltraSharp | `Kim2091/UltraSharp` [U] | CC BY-NC-SA 4.0 [U], NC | Eco/Balanced | [U] |
| 47 | SUPIR (SDXL-based) | `camenduru/SUPIR` / `Kijai/SUPIR_pruned` [U] | SUPIR NC license [U] | High/Max (12-24 GB) | [U] |
| 48 | SeedVR2 (3B/7B, image+video) | `ByteDance-Seed/SeedVR2-3B` [U] | Apache-2.0 [U] | High; sd.cpp supports it [V] | mixed |
| 49 | GFPGAN v1.4 / CodeFormer (faces) | `TencentARC/GFPGANv1` (Apache) [U]; `sczhou/CodeFormer` (S-Lab NC) [U] | GFPGAN **C**; CodeFormer **NC** | Eco | [U] |
| 50 | Kandinsky ImageSR 2.0 / Flash | [U] | [U] | sd.cpp support [V] | **gap** |

#### F. Background removal / segmentation / depth / vision utilities

| # | Model | HF repo | License | Tier | Status |
|---|---|---|---|---|---|
| 51 | BiRefNet (general, HR, lite) | `ZhengPeng7/BiRefNet`, `ZhengPeng7/BiRefNet_HR` [U], `BiRefNet_lite` [U] | MIT, **C** | Eco (lite on CPU) / Balanced; ONNX available | [V] license |
| 52 | RMBG-2.0 (BiRefNet-based) | `briaai/RMBG-2.0` | CC BY-NC 4.0, **NC**; gated [U] | Eco/Balanced | [V] license |
| 53 | RMBG-1.4 | `briaai/RMBG-1.4` | Bria NC [U] | Eco | [U] |
| 54 | SAM 3 (0.9B) | `facebook/sam3` | SAM License ("other"); **gated** | Balanced (Eco on CPU slow) | [V] |
| 55 | SAM 2.1 | `facebook/sam2.1-hiera-large` / `-tiny` | Apache-2.0 [U], **C** | Eco (tiny) / Balanced | [U] |
| 56 | Depth Anything V2 | `depth-anything/Depth-Anything-V2-Small-hf` (Apache), `-Base/-Large-hf` (CC BY-NC) | mixed [U] | Eco (Small, ONNX/CPU) | [U] |
| 57 | Depth Anything 3 | `depth-anything/da3-small`, `DA3-BASE` (Apache); `DA3-LARGE-1.1`, `da3-giant`, `DA3NESTED-GIANT-LARGE` (CC BY-NC); ONNX `SpatialHub/depth-anything-3-onnx` | mixed | Eco (small/base) / Balanced | [V] (license conflicts noted) |
| 58 | Florence-2 (captioning, detection, OCR-free grounding) | `microsoft/Florence-2-large` / `-base` | MIT [U] | Eco | [U] |

### Inferences
- **Default commercial-safe text-to-image picks per tier:**
  - Eco: SD 1.5 + LCM/SDXS, or SDXL-Lightning via OpenVINO or sd.cpp.
  - Balanced: Z-Image-Turbo GGUF Q4-Q6, or FLUX.2 klein 4B quantized.
  - High: Z-Image-Turbo FP8/BF16, FLUX.2 klein 4B, Qwen-Image-2512 GGUF.
  - Max: Qwen-Image-2512 FP8, Ming-Image-0.2-Design int8 (MIT), or FLUX 3 Klein for users under the $5M threshold.
- **Biggest licensing traps for a store:** FLUX.1-dev, Kontext and Fill; FLUX.2 dev and klein 9B; Qwen-Image-2.1 and its ControlNet; RMBG-2.0; Fibo 2.0; Ideogram 4; CodeFormer; 4x-UltraSharp; SUPIR; anything built on InsightFace (InstantID, PuLID, IP-Adapter-FaceID); and DA3 Large/Giant. The store should show a license badge and block or warn for commercial use.
- **Gating is a store UX problem.** Gated models need the user's HF token and license acceptance, or a pre-licensed mirror. Redistributing gated FLUX weights from a store mirror probably breaches the license.
- **stable-diffusion.cpp** is the best single runtime for an offline desktop store. It covers almost every 2026 model, has a Vulkan backend (AMD/Intel GPUs) and a CPU backend, loads GGUF files, and supports ESRGAN. ComfyUI is the fallback for ControlNet/IP-Adapter/identity on FLUX/Qwen and for segmentation nodes.
- The leaderboard is changing month to month (Sep: Qwen-Image-2.1; Oct: FLUX 3 Klein; Nov: Ming/H3). The catalog should be data-driven and refreshed often.

### Gaps
- VRAM figures for HiDream-O1-Image, ERNIE-Image and GLM-Image were not found.
- No consumer timings exist for Ming-Image-0.2-Design.
- FLUX 3 Klein VRAM figures conflict: 25-31 GB on the card, ~14 GB NVFP4 per gpuwerk, ~8 GB INT8 per thundercompute.
- FLUX.2 klein 4B VRAM figures conflict: 13 GB vs 8 GB.
- The SAM 3 license text was not read; it is listed as "other". Check whether the SAM License allows commercial use.
- The InfiniteYou license and the exact HF IDs for Step1X-Edit-v1p2, Qwen-Image-Edit-2511 GGUF and SeedVR2 were not verified.
- Licenses for Sana, Chroma, Lumina, OmniGen2, 4x-UltraSharp, SUPIR, GFPGAN and CodeFormer are [U].
- Whether newer editing or identity models (e.g. Z-Image-Edit, Qwen-Image-Edit successors, new FLUX ControlNets for FLUX.2/3) were released in late 2026 was not checked.
- Civitai popularity stats and r/StableDiffusion consensus were not consulted (budget).

---

## Q2. Which run acceptably on CPU or 4 GB GPUs?

### Takeaway
On CPU, only small or distilled UNet models are practical: SD 1.5 with LCM or SDXS, and 1-2 step SDXL distillations (Hyper-SD/Lightning/Turbo). On an i7-12700 with OpenVINO they generate in about 1-13 s. Modern DiTs (Z-Image, FLUX, Qwen) need at least ~5 GB even at Q4 GGUF and are borderline on 4 GB with sd.cpp offloading. Utility models (BiRefNet-lite, RMBG, Depth Anything Small, Real-ESRGAN, LaMa, SAM 2.1-tiny) all run acceptably on CPU.

### Cited Findings
FastSD CPU benchmarks (OpenVINO, Intel Core i7-12700) — [GitHub fastsdcpu](https://github.com/rupeshs/fastsdcpu):
- SDXS-512-0.9 (SD1.5-class, 512x512): **0.82 s** with OpenVINO + TAESD.
- SD1.5 table: 4.8 s on PyTorch vs 3.8 s on OpenVINO.
- Hyper-SD SDXL 1-step at 768x768: 13 s with OpenVINO, 6.3 s with TAESDXL.
- SDXL 2-step: 18 s on PyTorch, 12 s on OpenVINO, 10 s with TAESDXL.
- RAM: LCM-LoRA mode needs ~4 GB system RAM; OpenVINO standard mode needs ~11 GB.

Other findings:
- A secondary-source estimate (not a benchmark) puts stock SD 1.5 at 20-30 steps on CPU at roughly 2-4 minutes per image — [localaimaster](https://localaimaster.com/blog/image-generation-without-gpu)
- stable-diffusion.cpp supports a CPU backend (AVX/AVX2/AVX512) plus Vulkan/OpenCL/SYCL. Its memory savers include flash attention, VAE tiling and TAESD. It publishes no CPU timings — [GitHub sd.cpp](https://github.com/leejet/stable-diffusion.cpp)
- The Z-Image-Turbo Q2_K GGUF is 3.64 GB and Q4_K_M is 4.98 GB. Guides say GGUF needs ~6 GB minimum and ~8 GB recommended VRAM. The sd.cpp project has a wiki page on running it on 4 GB VRAM (not verified) — [alphasignal](https://alphasignal.ai/news/unsloth-shrinks-alibaba-s-z-image-turbo-to-3-64-gb-for-consumer-gpus); [HF moonbox-dev](https://huggingface.co/moonbox-dev/Z-Image-Turbo-GGUF)

### Inferences
- **Eco tier text-to-image shortlist:**
  - SD 1.5 + LCM-LoRA, or SDXS-512: CPU, 1-5 s.
  - SDXL-Lightning / Hyper-SD / SDXL-Turbo at 1-4 steps: CPU, 6-20 s at 768-1024 px.
  - Z-Image-Turbo Q2/Q3 GGUF via sd.cpp on 4 GB GPUs with offload: experimental; quality loss at Q2 is likely.
  - Sana-Sprint and PixArt-Sigma: [U] potentially usable on 4 GB if the text encoder is offloaded to CPU.
- **Eco utility tools** (BiRefNet-lite/RMBG ONNX, Depth Anything V2/3 Small, Real-ESRGAN via ncnn/ONNX, LaMa, SAM 2.1-tiny, Florence-2-base) should all be CPU-friendly. This is [U] and was not benchmarked this session.

### Gaps
- There are no measured CPU or 4 GB timings for stable-diffusion.cpp with any model, or for Z-Image/FLUX GGUF on 4 GB cards.
- No AMD/Vulkan or Apple-silicon timings were found.
- No CPU timings were found for BiRefNet, SAM 3 or DA3.

---

## Q3. Which are gated on Hugging Face?

### Takeaway
Confirmed gated this session: FLUX 3 Image Klein, SAM 3 and Fibo 2.0. From prior knowledge, these are also gated: all Black Forest Labs "dev" weights (FLUX.1-dev/Kontext/Fill/Krea, FLUX.2-dev, likely FLUX.2 klein 9B), all SD 3.5 models, RMBG-2.0 and RMBG-1.4, and models needing gated Llama encoders (HiDream-I1). The Apache/MIT models (Z-Image, Qwen-Image family, FLUX.1-schnell, FLUX.2 klein 4B, BiRefNet, Ming-Image) are generally ungated, though that was mostly unverified per repo.

### Cited Findings
- FLUX 3 Image Klein: "Gated: Yes… agree to share your Hugging Face information and accept the license" — [HF card](https://huggingface.co/black-forest-labs/flux-3-image-klein)
- SAM 3: "You need to agree to share your Hugging Face information to access this model" — [HF sam3](https://huggingface.co/facebook/sam3)
- Fibo 2.0: CC BY-NC 4.0, gated — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)

### Inferences
- The store should use the user's own HF token and accept licenses through an in-app flow, or link out to the HF accept page. It should not re-host gated weights.
- Community quantized mirrors of gated models (e.g. city96 GGUFs of FLUX.1-dev) are often ungated but still carry the NC license. Being downloadable does not make a model commercially usable.

### Gaps
- Gating was not individually confirmed for: FLUX.1-dev/Kontext/Fill, FLUX.2-dev, FLUX.2 klein 9B/4B, SD 3.5, RMBG-2.0, Qwen-Image-2.1, HunyuanImage, Ming-Image, HiDream-O1, Step1X-Edit, InfiniteYou and DA3.

---

## Q4. Typical render times per tier

### Takeaway
At 1024x1024 on a Max-tier RTX 4090/5090:
- Distilled models: Z-Image-Turbo ~3-3.5 s, FLUX 3 Klein INT8 ~4 s, Qwen-Image-2.1 BF16 at 20 steps ~8-10 s, FLUX.1-dev FP8 ~9-11 s.
- FLUX.2 [dev] FP8: 68-145 s.

On a High-tier 16 GB RTX 5060 Ti, FLUX 3 Klein takes 6-8 s. On Eco CPU, distilled SD 1.5/SDXL takes ~1-13 s, while stock SD 1.5 takes minutes.

### Cited Findings
- **Z-Image-Turbo:** RTX 5090 **3.5 s** (1024², 9 steps); RTX 4090 **~3 s** (1536x1024) — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **FLUX 3 Image Klein:** RTX 5090 **~4 s** (1 MP, 16 steps, INT8); RTX 4070 **under 9 s**; RTX 5060 Ti 16 GB **6.0 s INT8 / 7.8 s NVFP4** (1024², 16 steps); base model at 50 steps on DGX Spark 43.8 s — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **Qwen-Image-2.1:** RTX 5090 **8.39 s at 575 W / 10.01 s at 400 W** (BF16, 1024², 20 steps) — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **FLUX.2 [dev]:** RTX 5090 **68-145 s** (FP8 mixed, 1024², 20 steps) — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **FLUX.1 [dev] FP8 (ComfyUI):** RTX 5090 **8.84 s**, RTX 4090 **11.28 s** — [gpuwerk](https://gpuwerk.com/blog/local-image-generation-models/)
- **CPU (i7-12700, OpenVINO):** SDXS 512² 0.82 s; SD1.5 LCM 3.8 s; Hyper-SD SDXL 1-step 768² 6.3-13 s; SDXL 2-step 10-12 s — [fastsdcpu](https://github.com/rupeshs/fastsdcpu)

### Inferences
Rough planning numbers for store UI copy. These are extrapolated, not measured.

| Tier | Model | Estimated time per image |
|---|---|---|
| Eco | SD1.5-LCM / SDXS on CPU | 1-5 s |
| Eco | SDXL 1-4 step on CPU | 6-20 s |
| Eco | Stock SD1.5 on CPU | 1-4 min |
| Balanced (8 GB) | SDXL 25 steps | ~10-20 s |
| Balanced (8 GB) | Z-Image-Turbo Q4 GGUF | ~10-20 s |
| Balanced (8 GB) | FLUX.1 Q4 20 steps | ~40-90 s |
| High (16 GB) | Z-Image-Turbo | ~5-8 s |
| High (16 GB) | FLUX 3 Klein | 6-9 s (measured) |
| High (16 GB) | Qwen-Image-2512 GGUF | ~30-60 s |
| Max (24 GB+) | Distilled models | 3-10 s (measured) |
| Max (24 GB+) | FLUX.2 dev | 1-2.5 min (measured) |

### Gaps
- No measured Balanced-tier (6-8 GB) timings for any DiT model were found this session. Balanced numbers above are estimates.
- No timings were found for editing models (Qwen-Image-Edit-2511, Kontext), upscalers (SUPIR, SeedVR2) or segmentation/depth models on consumer hardware.

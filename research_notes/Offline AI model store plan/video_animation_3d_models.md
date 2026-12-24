# Offline Video, Animation, Avatar and 3D Models for Consumer PCs (as of Dec 2026)

Research date: 2026-12-24. Budget-limited session (15 tool calls). Many web sources in this niche are SEO/vendor blogs; primary model cards were not all fetched. Every entry below is tagged:
- **[V]** = verified this session against a cited source (still often a secondary source; check HF card before shipping).
- **[PK]** = from researcher's prior knowledge (training data to ~mid-2026), NOT re-verified this session. Repo IDs and licenses tagged [PK] must be checked on Hugging Face before inclusion in the store.

Tier key: **Eco** = CPU or <=4 GB VRAM; **Balanced** = 6-8 GB; **High** = 12-16 GB; **Max** = 24 GB+.

---

## Q1. Which models lead each niche as of December 2026, and what are their repo IDs, licenses, VRAM, runtimes and tier fit?

### Takeaway
Video: Wan 2.2 (Apache-2.0) is still the default local, commercially safe video model; Wan 2.5, 2.6 and 3.0 are NOT open-weight. Newer open releases in 2026 (LTX-2.5, MiniMax H3, Kandinsky 6.0, LingBot-Video, MAGI-2, Wan-Animate-2) add options, but most are heavy or carry restrictive licenses. 3D: TRELLIS.2 (MIT, 24 GB, Linux-tested) and Hunyuan3D 2.1 (Tencent license, territory exclusions) lead open image-to-3D. Hunyuan3D 2.5/3.x remain API-only. Avatars: InfiniteTalk (Wan-based, heavy) leads full talking video. LatentSync 1.6 is the local default for dubbing existing video. Motion: HY-Motion 1.0 plus UniRig/Make-It-Animatable form the open text-to-animation and rigging stack.

### Cited Findings

#### Text-to-video / image-to-video
- **Wan 2.2 A14B (T2V/I2V)** [V]: `Wan-AI/Wan2.2-T2V-A14B`. 27B MoE with 14B active. Apache 2.0, so commercial use is allowed. The reference script needs 80 GB; with offloading it is about 16 GB (article estimate). FP8 experts are 14.29 GB each; repackaged files are in `Comfy-Org/Wan-2.2`. Runtimes: ComfyUI, Diffusers, WanGP, stable-diffusion.cpp (GGUF). Tier: High (offload) / Max. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **Wan 2.2 TI2V-5B** [V]: `Wan-AI/Wan2.2-TI2V-5B`, Apache 2.0. Runs on 8 GB with ComfyUI offloading and takes under 9 min for 5 s of 720p on one consumer GPU. The FP16 model is 10.00 GB and the FP8 umT5-XXL encoder is 6.74 GB. Runtimes: ComfyUI, Diffusers, WanGP, sd.cpp, mlx-video. Tier: Balanced. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **Wan 2.5 / 2.6 / 3.0 are NOT open** [V]: "As of 4 November 2026, neither the Wan-AI organisation on Hugging Face nor Wan-Video on GitHub had published weights for Wan 2.5 or later. ComfyUI offers Wan 3.0 only as an API node." — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **LTX-2.5 (Lightricks)** [V]: `Lightricks/LTX-2.5` (gated); code is in `Lightricks/LTX-2` on GitHub. 22B parameters. Generates synchronized audio (dialogue, ambient sound, effects) in the same pass. T2V, I2V and keyframe conditioning. Up to 4K through the DFR pipeline. Default output is 1024x1536 at 24 fps. **License:** LTX-2.x Community License, free under $10M annual revenue; a paid agreement is needed above that. Official minimum: 32 GB+ VRAM, 32 GB RAM, 100 GB disk, CUDA 12.7+. Runtimes: ComfyUI, and LTX Desktop (Windows/Linux/Mac). — [ltx.io](https://ltx.io/model/open-source). Weights were released 11 Aug 2026. INT8 transformer is 21.50 GB; INT8 Gemma 4 12B text encoder is 15.37 GB. Also runs in Diffusers and WanGP. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/). A third-party guide claims a 12 GB minimum, which conflicts with the official 32 GB. — [search summary of reapi.ai/others](https://reapi.ai/blog/best-open-source-ai-video-models-local-gpu-2026). Tier: Max (High only with aggressive quantization; unverified).
- **LTX-2.3 IC-LoRA LipDub** [V]: `Lightricks/LTX-2.3-22b-IC-LoRA-LipDub`. Gated community license, early beta. — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)
- **MiniMax H3** [V]: `MiniMaxAI/MiniMax-H3`, weights released 3 Aug 2026. 33B, with a 20B pruned version. **License excludes the US, EU, UK and South Korea**, and needs authorization above $20M revenue. That makes it a poor fit for a global store. GGUF starts at 6.72 GB; the author reports 5-6 GB VRAM at 480p in WanGP. One cited run took 559.67 s for 5 s at 1344x768 (50 steps) on two RTX 5090s. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/). Reported 1184 Elo on the Artificial Analysis I2V arena. — [search summary](https://fuser.studio/articles/best-open-source-video-models)
- **HunyuanVideo 1.5** [V]: `tencent/HunyuanVideo-1.5`, Nov 2025, 8.3B. Tencent license **not for the EU, UK or South Korea**, with a separate license above 100M MAU. Needs 14 GB with offloading (Tencent) or 6 GB in WanGP. Step-distilled 480p I2V takes under 75 s on an RTX 4090. FP8 builds are 8.33 GB per model, plus an FP8 Qwen2.5-VL 7B encoder (9.38 GB). Runtimes: ComfyUI, WanGP, sd.cpp. Tier: Balanced (WanGP) / High. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **Kandinsky 6.0 Lite (3B, MIT)** [V]: `kandinskylab/Kandinsky-6.0-Lite-5s-Diffusers`, Sep 2026. About 12 GB (estimate). Transformer is 7.48 GB; encoder is 16.60 GB. **Pro (29B, MIT)**: `kandinskylab/Kandinsky-6.0-Pro-pretrain-5s-Diffusers`, 80 GB-class. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **LongCat-Video (Meituan, 13.6B, MIT)** [V]: `meituan-longcat/LongCat-Video`. Transformer is 54.32 GB, with no quantized build listed. Runs in WanGP. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **LingBot-Video (Robbyant, Apache 2.0, 9 Jul 2026)** [V]: `robbyant/lingbot-video-moe-30b-a3b` (30B-A3B MoE), plus a 1.3B dense variant. GGUF builds run in stable-diffusion.cpp. VRAM not stated. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **MAGI-2-preview (Sand AI, Apache 2.0)** [V]: `sand-ai/MAGI-2-preview`, 307 GB download, eight Hopper GPUs. Not consumer-viable. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **Mochi 1** [V]: `genmo/mochi-1-preview`. **CogVideoX** [V]: `zai-org/CogVideoX-5b` (moved from THUDM). Both are older (2024). — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **FramePack** [V]: designed for about 6 GB VRAM. Produces 60 s (1,800 frames) at 30 fps with a 13B model, and its VRAM use does not grow with clip length. An RTX 4090 takes 1.5 s/frame with TeaCache or 2.5 s/frame without. Laptop RTX 3060/3070 Ti are about 4-8x slower. Another guide reports about 30 s/frame on 6 GB cards. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/framepack-can-generate-ai-videos-locally-with-just-6gb-of-vram), [stable-diffusion-art](https://stable-diffusion-art.com/framepack/), [pc.watch](https://pc.watch.impress.co.jp/docs/news/2009311.html)
- **Wan 2.1 1.3B** [V]: Wan2GP lists a 6 GB minimum, but the official peak at 540P is about 14.7 GB. The 6 GB figure depends on offloading profiles. — [Wan2GP MODELS.md](https://huggingface.co/spaces/USF00/Wan2GP_Demo/raw/main/docs/MODELS.md), [search summary](https://dev.to/purpledoubled/i-generated-ai-video-on-a-gtx-1660-heres-what-it-actually-takes-2i6l)
- **LTX-Video distilled (0.9.x 13B)** [V]: Wan2GP calls it "very fast", and the 13B distilled version makes videos in under 1 minute. No confirmed 6 GB laptop timing was found. — [Wan2GP docs](https://huggingface.co/spaces/USF00/Wan2GP_Demo/raw/main/docs/MODELS.md)
- Local generation is slow: one source cites Alibaba figures of about 9 minutes for 5 s of 720p on an unoptimized RTX 4090. — [search summary](https://www.dreampixelforge.com/blog/open-source-ai-video-generators)

#### Video upscaling / frame interpolation
- **SeedVR2** [V]: native ComfyUI support with video-upscale templates. — [ComfyUI docs](https://docs.comfy.org/tutorials/utility/seedvr2.md). Main community node: `numz/ComfyUI-SeedVR2_VideoUpscaler`, which uses block-swap to manage VRAM. HF repo `numz/SeedVR2_comfyUI` (Apache-2.0 per its README). GGUF builds are at `cmeka/SeedVR2-GGUF`. One guide reports 3-10 min to upscale 480p on an RTX 4050 6 GB with GGUF. A fork's notes claim the 3B model needs at least 18 GB, so VRAM claims conflict. VRAM rises with input resolution. — [GitHub numz](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler), [HF numz](https://huggingface.co/numz/SeedVR2_comfyUI/blob/b77d5dd95dba3f25e3a28064b76e6028a5152368/README.md), [Patreon guide](https://www.patreon.com/TheLocalLab/posts/free-seedvr2-ai-141334892). Tier: Balanced (GGUF, slow) / High.

#### Talking heads / lip sync / avatars
- **InfiniteTalk** [V]: `MeiGen-AI/InfiniteTalk` (GitHub). Audio-driven model that animates lips, head, body and expression. Built on Wan 2.1 14B, Apache 2.0 per one comparison. Ranked first in one blind test with 58% on speech sync. Reported problems: slow inference, memory pressure at 720p, degradation outside the face, and colour drift after about 1 minute from a single photo. — [Everypixel blind test](https://journal.everypixel.com/best-ai-lip-sync-talking-avatar), [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models), [Civitai workflow](https://civitai.com/models/2421221/infinitetalk-unlimited-length-sound-driven-video-generation). Tier: High/Max.
- **LatentSync 1.6** [V]: `bytedance/LatentSync` (GitHub). Described as "still the local model to beat for short social-video dubbing" and the "preferred local baseline for existing-video dubbing". — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models), [search summary](https://www.teamday.ai/blog/best-ai-avatar-models-2026)
- **KeySync** [V]: `antonibigata/keysync`, the closest A/B alternative to LatentSync. Issues: identity drift, artificial teeth. — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)
- **MuseTalk** [V]: `TMElyralab/MuseTalk`. Real-time, about 30 FPS on a V100. Issues: jitter, blurry mouth, OpenMMLab dependency friction. Code and weight licenses must be checked separately. — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)
- **Wav2Lip** [V]: `Rudrabha/Wav2Lip`. Issue reports cite non-commercial license terms, and quality is dated. — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)
- **Hallo/Hallo2** (`fudan-generative-vision/hallo`) and **EchoMimic** (`antgroup/echomimic`) [V]: portrait or presenter animation from a still image, not dubbing of existing video. **VideoReTalking** (`OpenTalker/video-retalking`): older multi-stage pipeline. **TalkVerse**: watchlist only. — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)
- **Other open avatar models named for 2026** [V, single secondary source]: LongCat-Video-Avatar 1.5 (MIT, May 2026), Wan2.2-S2V-14B, daVinci-MagiHuman (Apache 2.0). — [search summary of avatar roundups](https://sadtalker.ai/open-source-lip-sync-models). On fal, hosted InfiniteTalk, MultiTalk, Hunyuan Avatar, StableAvatar and MuseTalk are marked deprecated. That affects hosted API use only.

#### Pose / motion / character animation
- **Wan-Animate-2** [V]: GitHub `Wan-Video/Wan-Animate-2`, released 7 Aug 2026, Apache 2.0. Runs from a ComfyUI template or Diffusers. VRAM not stated. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **HY-Motion 1.0** [V]: `Tencent-Hunyuan/HY-Motion-1.0`, text-to-skeletal human motion. Upstream needs 26 GB for the full model or 24 GB for Lite, excluding the text encoder. 12-16 GB is "experimental" with `--encoder-device cpu`. Outputs animated FBX, retargeted through the `Aero-Ex/ComfyUI-HyMotion` node. — [yourunai guide](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation), [GitHub Aero-Ex](https://github.com/Aero-Ex/ComfyUI-HyMotion). Unofficial "online" HY-Motion sites (hunyuanmotion.org/.net) are not Tencent's. — [search summary](https://hunyuanmotion.org/). Tier: Max (High experimental).

#### Image-to-3D / text-to-3D
- **TRELLIS.2** [V]: `microsoft/TRELLIS.2-4B`, released 2025-12-16. MIT for the model and code, but its **nvdiffrast/nvdiffrec dependencies have separate NVIDIA license terms**. Needs 24 GB minimum and is **verified on Linux only**; the setup script compiles several CUDA extensions. On an H100 it takes about 3 s at 512³, 17 s at 1024³ and 60 s at 1536³. Exports one PBR GLB (base colour, roughness, metallic, opacity) with 4096 px textures. — [triposr.org comparison](https://triposr.org/blog/hunyuan3d-vs-trellis), [cinevva timeline](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026). Tier: Max.
- **TRELLIS v1** [V]: `microsoft/TRELLIS`, MIT, about 16 GB. Outputs mesh, 3D Gaussians or a radiance field. Text-to-3D models were released 2025-03-25. — [triposr.org](https://triposr.org/blog/hunyuan3d-vs-trellis), [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026). Tier: High.
- **Hunyuan3D 2.1** [V]: `Tencent-Hunyuan/Hunyuan3D-2.1`, 2025-06-13. 3.3B shape model plus 2B PBR paint model. **Tencent Hunyuan 3D 2.1 Community License**: commercial use is allowed only inside the licensed territory (**excludes the EU, UK and South Korea**), with a 1M MAU cap. It also bars using outputs to train non-Hunyuan models. VRAM: 10 GB for shape, 21 GB for texture, 29 GB for both. Outputs GLB/OBJ; the paint stage produces albedo/metallic/roughness at 4096 px. The README lists Windows, macOS and Linux support. — [triposr.org](https://triposr.org/blog/hunyuan3d-vs-trellis), [Hunyuan3D-2.1 README](https://raw.githubusercontent.com/Tencent-Hunyuan/Hunyuan3D-2.1/main/README.md). Tier: High (shape only) / Max (shape + texture).
- **Hunyuan3D 2.5 / 3.0 / 3.1 / 3.6 and Hunyuan3D-Buffalo 1.0** [V]: hosted API only, with no verified weights. — [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026), [search summary](https://supavoxel.com/models/hunyuan3d)
- **Hunyuan3D-2mini** [V]: `tencent/Hunyuan3D-2mini`, a 0.6B shape model. Has `--low_vram_mode` and a Turbo variant (`--enable_flashvdm`). License is tencent-hunyuan-community. A ComfyUI guide reports about 5 GB VRAM. The Hunyuan3D 2.0 pipeline needs 6 GB for shape and 16 GB for shape + texture. Community fork `deepbeepmeep/Hunyuan3D-2GP` claims shape generation on 4-6 GB through MMGP offloading (unverified). — [HF card](https://huggingface.co/tencent/Hunyuan3D-2mini), [GitHub Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2), [ComfyUI docs](https://docs.comfy.org/ko/tutorials/3d/hunyuan3D-2.md), [codersera Windows guide](https://codersera.com/blog/set-up-hunyuan3d-2-on-windows-a-step-by-step-guide/amp/). Tier: Balanced (shape) / High (with paint).
- **TripoSR** [V]: `stabilityai/TripoSR`, plain MIT. About 6 GB with CPU fallback; under 0.5 s on an A100. Outputs OBJ/GLB with vertex colours only, no PBR. Stability names Stable Fast 3D as its successor. — [triposr.org](https://triposr.org/blog/hunyuan3d-vs-trellis). Tier: Eco/Balanced.
- **Pixal3D (Tencent ARC)** [V, two secondary sources]: `TencentARC/Pixal3D`, May 2026, MIT, with an inference update in Sep 2026. Pixel-aligned image-to-3D producing textured GLB; used in the "Asset Forge" ComfyUI pipeline. — [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026), [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- **SAM 3D Objects (Meta)** [V]: 2025-11-19, custom SAM License. Outputs mesh and Gaussian splat, with GLB postprocessing. — [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026)
- **Hi3D v1.0** [V]: `hi3d-official/Hi3Dv1.0`, 2026-10-23. Refines geometry from a reference image plus a coarse mesh; geometry only, no textures. Hi3D Open License. — [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026)
- **Hosted-only 3D, not suitable for an offline store** [V]: Meshy 6/7/N1 (Meshy T2 weights promised but not released), Rodin Gen-2/2.5, Tripo P1.0/H3.1/P2.0. — [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026)

#### Auto-rigging
- **UniRig** [V]: predicts skeleton and skin weights for humans, animals and objects. MIT, needs a CUDA GPU with 8 GB or more. A successor, "SkinTokens", is mentioned. — [vi3w.in](https://vi3w.in/guides/mixamo-alternative). In ComfyUI, the ComfyUI-UniRig node wraps **Make-It-Animatable** (`jasongzy/Make-It-Animatable`), which turns GLB into a rigged FBX with finger bones. That rigged FBX is meant for posing, not playback. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)

#### Sprites / pixel art (game 2D assets)
- **FLUX.2-klein LoRAs** [V]: `limbicnation/pixel-art-lora` (FLUX.2-klein-4B) makes single character sprites on transparent backgrounds in few steps. A klein-9B LoRA generates LPC-style 4-direction walk sheets. A "4-Walk Small" sheet LoRA on klein-4B is about 88 MB. — [HF limbicnation](https://huggingface.co/limbicnation/pixel-art-lora), [search summary](https://huggingface.co/svntax-dev/pixel_spritesheet_4walk_small_lora_v1/blob/main/README.md)
- **SpriteForge** [V]: a character-swap LoRA on Qwen-Image-Edit-2511. It takes a reference character plus a sprite-sheet template and keeps the poses and frame layout. The author found that generating 4x4 sheets from scratch did not work, but editing a template did. — [SpriteForge blog](https://tantk.github.io/spriteforge-pipeline/blog)
- **Qwen-Image-2512 Pixel-Art LoRA** [V]: good retro results, but extreme proportions (chibi or very slender) can distort. — [CSDN review](https://aicoding.csdn.net/6a76a6ee662f9a54cb99c8e1.html)
- Older FLUX.1-dev pixel LoRAs (e.g. `UmeAiRT/FLUX.1-dev-LoRA-Modern_Pixel_art`) fall under the **FLUX.1 [dev] Non-Commercial License**. — [HF](https://huggingface.co/UmeAiRT/FLUX.1-dev-LoRA-Modern_Pixel_art)

### Inferences

**Catalog entries from prior knowledge [PK], to be verified on HF before shipping.** These are widely used and fill out the catalog:

| # | Model | HF repo (PK) | Task | License (PK) | VRAM / tier (PK) | Runtime | Windows notes (PK) |
|---|---|---|---|---|---|---|---|
| 1 | Wan 2.1 T2V 1.3B | `Wan-AI/Wan2.1-T2V-1.3B` | T2V 480p | Apache-2.0 | ~8 GB with offload (6 GB in WanGP); Balanced | ComfyUI, Diffusers, WanGP | Fine; SageAttention/Triton optional speedups need `triton-windows` |
| 2 | Wan 2.1 14B T2V/I2V (480P/720P) | `Wan-AI/Wan2.1-I2V-14B-480P` etc.; GGUF `city96/Wan2.1-T2V-14B-gguf`; fp8 `Kijai/WanVideo_comfy`; `Comfy-Org/Wan_2.1_ComfyUI_repackaged` | T2V/I2V | Apache-2.0 | 12-16 GB with fp8/GGUF Q4-Q5; High | ComfyUI-WanVideoWrapper (Kijai), native ComfyUI | Same |
| 3 | Wan 2.1 VACE (1.3B/14B) | `Wan-AI/Wan2.1-VACE-1.3B` / `-14B` | All-in-one edit, reference-to-video, pose/depth control | Apache-2.0 | Balanced (1.3B) / High (14B) | ComfyUI | Same |
| 4 | Wan 2.2 Animate-14B / S2V-14B | `Wan-AI/Wan2.2-Animate-14B`, `Wan-AI/Wan2.2-S2V-14B`; GGUF via QuantStack | Character replacement and animation; speech-to-video | Apache-2.0 | High (GGUF) / Max | ComfyUI | Same |
| 5 | HunyuanVideo (13B) and I2V | `tencent/HunyuanVideo`, `tencent/HunyuanVideo-I2V`; `Kijai/HunyuanVideo_comfy`, `city96/HunyuanVideo-gguf` | T2V/I2V | Tencent Hunyuan Community (excludes EU/UK/KR) | High with fp8/GGUF | ComfyUI | Geo-gate needed for EU/UK/KR users |
| 6 | FramePack (HunyuanVideo-based) | `lllyasviel/FramePackI2V_HY`, `lllyasviel/FramePack_F1_I2V_HY_20250503` | Long I2V | Inherits Tencent Hunyuan license | 6 GB; Balanced | Own Gradio app (official Windows one-click zip) | Good Windows support |
| 7 | LTX-Video 0.9.x (2B / 13B distilled) | `Lightricks/LTX-Video` | Fast T2V/I2V | LTXV Open Weights License (2B older versions OpenRAIL-M); revenue terms apply | 2B: Balanced; 13B distilled fp8: High | ComfyUI-LTXVideo, Diffusers | Fine |
| 8 | CogVideoX 2B/5B, 1.5-5B | `zai-org/CogVideoX-2b` (Apache-2.0), `zai-org/CogVideoX-5b` (CogVideoX License) | T2V/I2V | 2B Apache; 5B custom license | 2B ~4-6 GB with offload; Balanced | Diffusers, ComfyUI-CogVideoXWrapper | Fine; slow |
| 9 | Mochi 1 | `genmo/mochi-1-preview` | T2V | Apache-2.0 | High with offload | ComfyUI, Diffusers | Fine |
| 10 | SkyReels V2 (DF 1.3B / 14B) | `Skywork/SkyReels-V2-DF-1.3B-540P`, `Skywork/SkyReels-V2-I2V-14B-720P` | Infinite-length (diffusion forcing) T2V/I2V, Wan-based | License: verify (Skywork) | 1.3B Balanced; 14B High/Max | ComfyUI-WanVideoWrapper | Fine |
| 11 | RIFE (Practical-RIFE 4.x) | GitHub `hzwer/Practical-RIFE`; via `Fannovel16/ComfyUI-Frame-Interpolation` | Frame interpolation | MIT | Eco (also runs on CPU, plus ncnn-Vulkan builds for AMD/Intel) | ComfyUI, rife-ncnn-vulkan | Excellent; ncnn build needs no CUDA |
| 12 | FILM | `google-research/frame-interpolation` | Frame interpolation (large motion) | Apache-2.0 | Eco/Balanced | ComfyUI-Frame-Interpolation | Fine |
| 13 | Real-ESRGAN / animevideov3 | `xinntao/Real-ESRGAN` | Image/video upscale | BSD-3 | Eco (ncnn-Vulkan on CPU or any GPU) | ncnn, ComfyUI | Excellent |
| 14 | SeedVR2 3B/7B | `ByteDance-Seed/SeedVR2-3B`, `-7B`; `numz/SeedVR2_comfyUI`; `cmeka/SeedVR2-GGUF` | Video restore/upscale | Apache-2.0 | Balanced (GGUF, slow) - High | ComfyUI | Fine |
| 15 | LivePortrait | `KwaiVGI/LivePortrait` (HF: `KlingTeam/LivePortrait`) | Expression/pose retarget onto a still portrait, plus animal mode | Code MIT, but uses InsightFace detector models that are **non-commercial**; Kijai's ComfyUI port offers a MediaPipe alternative | Eco/Balanced (~4 GB), near real time | Own repo, ComfyUI-LivePortraitKJ | Animal mode needs a compiled X-Pose op (painful on Windows) |
| 16 | SadTalker | `vinthony/SadTalker` | Audio to talking head from a photo | Apache-2.0 (verify) | Eco/Balanced | Own repo, SD-WebUI ext | Dated deps |
| 17 | Hallo2 / Hallo3 | `fudan-generative-ai/hallo2`, `hallo3` | Long or high-resolution portrait animation | MIT (code); verify weights | Hallo2 High; Hallo3 (CogVideoX-based) Max | Own repo | Linux-first |
| 18 | MuseTalk 1.5 | `TMElyralab/MuseTalk` | Real-time lip sync | MIT code; verify weights | Balanced (~4-6 GB) | Own repo, ComfyUI | mmcv/mmpose install pain on Windows |
| 19 | LatentSync 1.5/1.6 | `ByteDance/LatentSync-1.6` (also `-1.5`) | Lip-sync dubbing of video | Apache-2.0 | 1.5 ~8 GB (Balanced); 1.6 ~18 GB (Max), per its README as I recall it | Own Gradio, ComfyUI-LatentSyncWrapper | Fine |
| 20 | EchoMimic V2/V3 | `BadToBest/EchoMimicV2` | Audio-driven half-body avatar | Apache-2.0 | High | Own repo, ComfyUI | Fine |
| 21 | InfiniteTalk / MultiTalk | `MeiGen-AI/InfiniteTalk` | Long audio-driven talking video (Wan 2.1-based) | Apache-2.0 | High (GGUF/fp8 via Kijai wrapper) / Max | ComfyUI-WanVideoWrapper | Fine |
| 22 | HunyuanVideo-Avatar | `tencent/HunyuanVideo-Avatar` | Multi-character audio avatar | Tencent license (geo-restricted) | Max | Own repo | Linux-first |
| 23 | AnimateDiff (SD1.5 v3 / SDXL) | `guoyww/animatediff` | Short stylized animation loops | Apache-2.0 | Balanced (SD1.5 ~6 GB) | ComfyUI-AnimateDiff-Evolved | Fine; legacy but cheap |
| 24 | MimicMotion | `tencent/MimicMotion` | Pose-guided dance video (SVD-based) | Tencent license; SVD base under Stability license | High | Own repo, ComfyUI | Fine |
| 25 | UniAnimate-DiT | `ZheWang123/UniAnimate-DiT` | Pose-driven animation on Wan 14B | Apache-2.0 (verify) | High/Max | Own repo, Kijai wrapper | Fine |
| 26 | MoMask | GitHub `EricGuo5513/momask-codes` | Text-to-motion (HumanML3D) | MIT code, but SMPL body model and HumanML3D data are **research-only** | Eco/Balanced (small) | Own repo | Fine; outputs SMPL joints, which need retargeting |
| 27 | Stable Fast 3D (SF3D) | `stabilityai/stable-fast-3d` (gated) | Image to UV-textured mesh in about 1 s | **Stability AI Community License**: free under $1M annual revenue, Enterprise license above | Balanced (~6-7 GB) | Own repo, ComfyUI | Needs compiled texture-baker/uv-unwrapper C++ ops; prebuilt wheels help |
| 28 | SPAR3D | `stabilityai/stable-point-aware-3d` (gated) | Image to mesh with point-cloud editing step | Stability Community License | Balanced/High (~7-10 GB) | Own repo | Same as SF3D |
| 29 | InstantMesh | `TencentARC/InstantMesh` | Multiview to mesh | Apache-2.0 | High (~10-16 GB) | Own repo, ComfyUI-3D-Pack | nvdiffrast needed; older |
| 30 | TripoSG | `VAST-AI/TripoSG` | High-fidelity image to shape (untextured) | MIT | High (~8-12 GB) | Own repo, ComfyUI | Needs diso / custom kernels |
| 31 | Step1X-3D | `stepfun-ai/Step1X-3D` | Image to shape + texture | Apache-2.0 | Max (shape ~ High) | Own repo | Custom rasterizer and kernels; Linux-first |
| 32 | Hi3DGen | `Stable-X/trellis-normal-v0-1` | Normal-bridged high-detail geometry (TRELLIS-based) | MIT | High | Own repo | spconv/kaolin |
| 33 | Direct3D-S2 | `wushuang98/Direct3D-S2` | High-res sparse-volume image to 3D | MIT | Max | Own repo | Linux-first |
| 34 | MV-Adapter / Hunyuan3D-Paint | `huanngzh/mv-adapter`; paint in `tencent/Hunyuan3D-2` | Texturing an existing mesh | Apache-2.0 / Tencent | High | ComfyUI-MVAdapter, Hunyuan3D | custom_rasterizer build on Windows |
| 35 | UniRig | `VAST-AI/UniRig` | Auto-rig (skeleton + skin) | MIT | Balanced/High (8 GB+) | Own repo, ComfyUI-UniRig | Needs flash-attn and spconv (hard on Windows) |
| 36 | HY-Motion 1.0 | `tencent/HY-Motion-1.0` | Text-to-motion (FBX) | Tencent license (verify territory) | Max (High with CPU encoder) | ComfyUI-HyMotion | Experimental on Windows |
| 37 | Gaussian splatting: Brush / gsplat | GitHub `ArthurBrussee/brush` (Apache-2.0, WebGPU, runs on any GPU); `nerfstudio-project/gsplat` (Apache-2.0) | Photo or video capture to 3DGS scene | Apache-2.0 | Brush: Balanced, AMD/Intel OK; gsplat High | Standalone exe / Python | Brush has native Windows binaries; gsplat compiles CUDA |
| 38 | HunyuanWorld 1.0 / WorldMirror | `tencent/HunyuanWorld-1` and related | Image to 360 panorama world / 3DGS | Tencent license (geo-restricted) | Max | Own repo | Linux-first |

- Wan 2.x (Apache-2.0) and its ecosystem should be the backbone of the video section. Its license is the only one among the major families that is fully permissive worldwide, and it has the most quantized community builds (Kijai fp8, city96/QuantStack GGUF, Comfy-Org repackaged).
- Tencent models (HunyuanVideo, Hunyuan3D, HY-Motion, FramePack by inheritance) need a geo-gate or a license-acceptance screen in the store. Their terms exclude EU, UK and South Korea users.
- MiniMax H3's exclusion of the US, EU, UK and South Korea makes it unsuitable for a general store despite its quality. Exclude it or hide it behind a region check.
- LTX-2.5 and Stability models (SF3D, SPAR3D) are fine for indie users under the revenue thresholds ($10M for LTX, $1M for Stability). The store should show those thresholds.
- The leading 3D models are Linux-first (TRELLIS.2 verified on Linux only). On Windows, ship prebuilt wheels (nvdiffrast, spconv, flash-attn, diso, custom_rasterizer) or use community ComfyUI packs (e.g. ComfyUI-3D-Pack, Trellis2 nodes).

### Gaps
- No primary-source confirmation this session for most [PK] repo IDs, licenses or VRAM numbers (SkyReels license, MuseTalk weight license, LatentSync 1.6 VRAM, UniRig flash-attn requirement, Step1X-3D/TripoSG VRAM).
- Not verified: whether LTX-2.5 has an official distilled or fp8 HF repo usable on 16-24 GB, or what the LTX-2 (2.0) and 2.3 release dates were.
- No 3D Arena leaderboard snapshot was fetched, so there is no objective ranking of TRELLIS.2 vs Hunyuan3D 2.1 vs Pixal3D.
- LongCat-Video-Avatar 1.5, daVinci-MagiHuman, Wan-Animate-2, Kandinsky 6.0, LingBot-Video and MiniMax H3 each appeared in only one secondary source. They are post-cutoff releases, so treat them as plausible but unverified on HF.
- No verified Godot- or Unity-specific import documentation for these 3D outputs.

---

## Q2. Which are realistic on 6-8 GB GPUs (and CPU) via offloading or quantization?

### Takeaway
On 6-8 GB, the proven paths are FramePack (6 GB, constant VRAM), Wan 2.2 TI2V-5B (8 GB with offload), Wan 2.1 1.3B (6 GB in WanGP), HunyuanVideo 1.5 (6 GB in WanGP), the MiniMax H3 GGUF (5-6 GB at 480p, but license-restricted), SeedVR2 GGUF (slow), Hunyuan3D-2mini shape (~5 GB), TripoSR (~6 GB or CPU) and UniRig (8 GB). All are slow: expect minutes to tens of minutes per clip. Eco/CPU tier is essentially limited to RIFE/Real-ESRGAN (ncnn), TripoSR CPU, LivePortrait and small sprite LoRAs.

### Cited Findings
- FramePack: 6 GB VRAM, 60 s clips, constant VRAM regardless of length. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/framepack-can-generate-ai-videos-locally-with-just-6gb-of-vram), [stable-diffusion-art](https://stable-diffusion-art.com/framepack/)
- FramePack speed: 4090 at 1.5-2.5 s/frame; laptop 3060/3070 Ti about 4-8x slower; one guide gives about 30 s/frame on 6 GB cards. — [pc.watch](https://pc.watch.impress.co.jp/docs/news/2009311.html), [docs.clore.ai](https://docs.clore.ai/guides/video-generation/framepack)
- Wan 2.2 TI2V-5B: 8 GB with ComfyUI offloading. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- HunyuanVideo 1.5: 6 GB in WanGP. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- MiniMax H3: GGUF from 6.72 GB, 5-6 GB at 480p in WanGP (author's report). — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- Wan 2.1 1.3B: 6 GB minimum per Wan2GP versus a 14.7 GB official peak at 540P. Low VRAM depends on offload profiles that trade speed for memory. — [Wan2GP MODELS.md](https://huggingface.co/spaces/USF00/Wan2GP_Demo/raw/main/docs/MODELS.md)
- WanGP (deepbeepmeep) runs Wan/Hunyuan/LTX with quantized weights on 8 GB or AMD GPUs. — [search summary](https://vdf.ai/blog/best-local-video-generation-models/); a VRAM chart covers 10 projects from 4 GB to 80 GB. — [aiposthub](https://www.aiposthub.com/en/how-much-vram-do-you-need-for-local-ai-video-a-chart-of-10-projects-including-comfyui-and-wangp-from-4gb-to-80gb-en-448f5d/)
- SeedVR2 GGUF on an RTX 4050 6 GB: 3-10 min to upscale 480p. — [Patreon guide](https://www.patreon.com/TheLocalLab/posts/free-seedvr2-ai-141334892)
- Hunyuan3D-2mini about 5 GB; Hunyuan3D 2.0 shape 6 GB; 2GP fork claims 4-6 GB. — [ComfyUI docs](https://docs.comfy.org/ko/tutorials/3d/hunyuan3D-2.md), [codersera](https://codersera.com/blog/set-up-hunyuan3d-2-on-windows-a-step-by-step-guide/amp/)
- TripoSR about 6 GB with CPU fallback. — [triposr.org](https://triposr.org/blog/hunyuan3d-vs-trellis)
- UniRig needs 8 GB+. — [vi3w.in](https://vi3w.in/guides/mixamo-alternative)
- Asset Forge (Pixal3D-based) 3D pipeline: 8 GB minimum for low-poly static assets with animation skipped; 12-16 GB for standard assets with experimental animation; 32 GB+ for the full pipeline. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- FLUX.2-klein-4B pixel LoRAs are the "lightest option" for sprites. — [HF limbicnation](https://huggingface.co/limbicnation/pixel-art-lora)

### Inferences
- **Suggested tier mapping for the store:**
  - **Eco (CPU / <=4 GB):** RIFE (rife-ncnn-vulkan), Real-ESRGAN (ncnn), TripoSR (CPU, slow), LivePortrait (~4 GB), Hunyuan3D-2mini via 2GP (claimed), AnimateDiff SD1.5 at low resolution (borderline), Brush splatting (WebGPU).
  - **Balanced (6-8 GB):** FramePack, Wan 2.1 1.3B / VACE 1.3B, Wan 2.2 TI2V-5B (offload), HunyuanVideo 1.5 (WanGP), LTX-Video 2B, SkyReels V2 1.3B, SeedVR2 GGUF, MuseTalk, LatentSync 1.5, Hunyuan3D-2mini shape, SF3D, TripoSR, UniRig, FLUX.2-klein-4B sprite LoRAs.
  - **High (12-16 GB):** Wan 2.1/2.2 14B in fp8/GGUF Q4-Q5, LTX-Video 13B distilled, HunyuanVideo 1.5 native, InfiniteTalk GGUF, Wan2.2-Animate GGUF, TRELLIS v1, Hunyuan3D 2.1 shape-only, TripoSG, SPAR3D, SeedVR2 3B, Kandinsky 6.0 Lite.
  - **Max (24 GB+):** TRELLIS.2, Hunyuan3D 2.1 shape + paint (29 GB), LTX-2.5 (32 GB official), HY-Motion (24-26 GB), Step1X-3D, LatentSync 1.6, InfiniteTalk 720p, Hallo3.
- WanGP is the strongest single "low-VRAM runtime" to bundle for video because it already handles quantization and offload profiles across Wan, Hunyuan and LTX. ComfyUI with Kijai/city96 builds is the main alternative.
- System RAM matters for offloading: 6-8 GB VRAM paths usually need 32 GB system RAM for 14B-class models (an inference from offload design; not quantified by a source here).

### Gaps
- No verified benchmark of LTX-Video distilled on 6-8 GB laptops.
- No AMD/ROCm or Intel Arc verification for any model except general WanGP claims.
- No verified VRAM figures for Stable Fast 3D, SPAR3D, TripoSG or Step1X-3D (search found none).

---

## Q3. What output formats do the 3D models produce, and how do they import into Blender, Unity and Godot?

### Takeaway
GLB (glTF 2.0 binary) is the de facto output of modern image-to-3D models: TRELLIS.2, Hunyuan3D, Pixal3D, TripoSR and SAM 3D all export it. GLB imports natively into Blender and Godot. Rigging and motion tools output FBX. Gaussian-splat outputs (.ply) need plugins in game engines.

### Cited Findings
- TRELLIS.2 exports one PBR-ready GLB (base colour, roughness, metallic, opacity, 4096 px). Hunyuan3D 2.1 exports GLB/OBJ with PBR maps (no opacity). TripoSR exports OBJ/GLB with vertex colours, optionally baked to a UV texture. TRELLIS v1 can also output 3D Gaussians or a radiance field. — [triposr.org](https://triposr.org/blog/hunyuan3d-vs-trellis)
- SAM 3D Objects outputs a mesh plus a Gaussian splat, with GLB postprocessing. Hi3D outputs refined geometry without textures. — [cinevva](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026)
- Pipeline outputs (Asset Forge): textured GLB; rigged FBX (`*_rigged_mia.fbx`, for posing only); animated FBX (HY-Motion retarget); "Matte GLB" variant with roughness 0.65 and metallic 0. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- Blender import: File → Import → glTF 2.0 for GLB; File → Import → FBX for animation (use the retargeted animated FBX, not the rigged-only FBX). Set 30 fps. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- HY-Motion exports need checks for scale, axis orientation and foot contact before production use. — [hunyuanmotion.org (unofficial site)](https://hunyuanmotion.org/)
- AI outputs are "editable starting points, not production-ready". Topology and skinning are not guaranteed. Crossed arms or hidden hands merge into the torso and break rigging. Capes and skirts need extra skin or cloth work. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- The StableGen Blender addon backend bundles SDXL/Qwen texturing, PBR decomposition, TRELLIS.2, HY-Motion and UniRig, with GLB/FBX output for Blender and Unity. — [GitHub stablegen-runpod-template](https://github.com/thecookiezen/stablegen-runpod-template)

### Inferences
- From general engine knowledge, not sourced this session:
  - **Godot 4** imports .glb/.gltf natively, including PBR and skeletal animation. FBX goes through the built-in ufbx importer in Godot 4.3+.
  - **Unity** imports FBX/OBJ natively, but GLB needs the `com.unity.cloud.gltfast` (glTFast) package.
  - **Blender** is the best hub: import GLB, retopologize or decimate, then export FBX for Unity or GLB for Godot.
- The store should (a) default to GLB output, (b) offer a one-click "convert to FBX/OBJ" step via headless Blender or trimesh/assimp, and (c) offer a decimation/low-poly target, since raw AI meshes are often 100k-1M+ triangles. Asset Forge's 8k-triangle prop preset is a reference point.
- For splats (.ply/.spz), the engine path needs plugins (e.g. Unity Gaussian Splatting, Godot splat addons), so splats suit scene previews more than game-ready assets.

### Gaps
- No primary-source documentation was fetched for Unity glTFast or Godot import of AI-generated GLBs with PBR, or for per-model triangle counts and UV quality.
- No verified info on whether UniRig's output works directly with Unity Humanoid / Mecanim retargeting.

---

## Q4. What proven pipelines exist: text → image → 3D → rig → animate, and story → storyboard → video → voice → lip-sync?

### Takeaway
A working, documented local 3D character pipeline exists: Qwen-Image (concept) → Pixal3D or TRELLIS.2 (GLB) → Make-It-Animatable/UniRig (rigged FBX) → HY-Motion (animated FBX) → Blender. It needs 8 GB for static assets and about 32 GB for the full animated pipeline. For video storytelling, the open stack is an image model for storyboards, then Wan 2.2/FramePack/LTX for shots, then TTS, then InfiniteTalk (generate) or LatentSync (dub). LTX-2.5 can generate audio natively.

### Cited Findings
- Documented local 3D pipeline: Qwen Image 2.1 (`Qwen/Qwen-Image-2.1`) text→PNG → Pixal3D (`TencentARC/Pixal3D`) image→textured GLB → Make-It-Animatable via ComfyUI-UniRig, GLB→rigged FBX → HY-Motion 1.0 via ComfyUI-HyMotion, text→animated FBX → Blender. Wrapped by "Asset Forge" (`Noamcelermajer/comfyui-text-to-3d-mcp`). About 14 GB of weights for the UniRig + HyMotion part. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- Windows pitfalls in that pipeline: Python 3.12 required; PowerShell execution policy bypass; port clashes on 8000/8188; the UniRig COMBO input bug (issue #51) needs a patch; FBX SDK shutdown workaround; hard links need both folders on the same drive; do not replace the CUDA PyTorch. The installer is unverified on a fresh Windows install. — [yourunai](https://www.yourunai.com/guides/local-ai-3d-characters-and-animation)
- StableGen (Blender addon) offers an alternative Blender-centric pipeline: texturing (SDXL / Qwen Image Edit), PBR decomposition, TRELLIS.2 image/text-to-3D, plus HY-Motion and UniRig. — [GitHub stablegen-runpod-template](https://github.com/thecookiezen/stablegen-runpod-template)
- Sprite pipeline: Qwen-Image-Edit-2511 with the SpriteForge LoRA takes a character reference plus a sprite-sheet template and returns a sheet that keeps the poses and layout. Template editing beats generating from scratch. — [SpriteForge](https://tantk.github.io/spriteforge-pipeline/blog)
- Talking-video stage: InfiniteTalk for full audio-driven talking or body video from a photo or video; LatentSync 1.6 for dubbing existing clips; MuseTalk for fast previews. Hallo/EchoMimic are for presenter portraits only. — [instavar](https://instavar.com/research/ai-video/open-source-lip-sync-models)
- LTX-2.5 generates dialogue, ambient sound and effects in the same pass as video, which could fold the voice step into video generation for High/Max users. — [ltx.io](https://ltx.io/model/open-source)
- Wan 2.2-S2V-14B (speech-to-video) and LongCat-Video-Avatar 1.5 are further open audio-driven options. — [search summary](https://sadtalker.ai/open-source-lip-sync-models)

### Inferences
- **Recommended store "recipes":**
  1. **Game prop (Balanced):** FLUX.2-klein / Qwen-Image → background removal → Hunyuan3D-2mini or SF3D → GLB → auto-decimate → export GLB/FBX.
  2. **Game character (High/Max):** concept image (T-pose prompt, arms apart, hands visible, per the rigging caveat) → TRELLIS.2 / Hunyuan3D 2.1 / Pixal3D → UniRig or Make-It-Animatable → HY-Motion clip → Blender/engine.
  3. **2D sprite (Balanced):** FLUX.2-klein pixel LoRA for single sprites; Qwen-Image-Edit + SpriteForge template for walk/attack sheets.
  4. **Short story video (Balanced → High):** LLM writes the script and shot list → image model makes storyboard frames → Wan 2.2 TI2V-5B / FramePack / Wan 14B I2V per shot → RIFE to 24-60 fps → SeedVR2 or Real-ESRGAN upscale → local TTS (covered by another researcher) → InfiniteTalk (generate talking shots) or LatentSync (dub) → ffmpeg concat.
  5. **Talking avatar (Eco/Balanced):** LivePortrait (driving video) or SadTalker/MuseTalk (audio) for low-end machines.
- Chaining many models per recipe means the store needs a shared runtime (ComfyUI or WanGP backend) rather than per-model Python environments. Otherwise Windows dependency conflicts (flash-attn, spconv, nvdiffrast, mmcv) will multiply.

### Gaps
- No end-to-end timing benchmarks were found for either pipeline on consumer hardware.
- No verified, documented open pipeline that automatically keeps character consistency across storyboard shots. Reference/subject-to-video models such as Wan VACE are the likely tool, but this was not verified.
- Licensing of the combined output (e.g. Tencent's clause barring use of outputs to train non-Hunyuan models) for commercial indie games was not reviewed by a lawyer-grade source.

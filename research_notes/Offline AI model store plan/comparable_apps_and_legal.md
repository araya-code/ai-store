# Comparable Local-AI Desktop Apps and Legal/Licensing Considerations for "AI Store" (as of 24 Dec 2026)

Method note: GitHub license, star and activity figures were pulled live from the GitHub REST API (`api.github.com/repos/<owner>/<repo>`) on 2026-12-24. Repo URLs are cited as sources for those figures. Items from background knowledge that I could not verify this session are kept in "Gaps", marked UNVERIFIED.

## 1. Existing apps: what they do, how they install, catalog format, strengths, complaints, license (can we reuse code?)

### Takeaway
The field splits into three groups. (a) LLM runners/chat apps: Ollama, LM Studio, Jan, GPT4All, LocalAI, AnythingLLM, Msty, Open WebUI, text-generation-webui ("textgen"), Lemonade, Foundry Local. (b) Image/video UI managers: ComfyUI (+ Desktop, Manager), Stability Matrix, SwarmUI, Invoke, Fooocus/Forge, Krita AI Diffusion. (c) Generic "1-click launchers": Pinokio, LynxHub. Only Pinokio aims at "any AI app", and it uses executable JSON scripts. Code you can reuse freely is under MIT/Apache: Pinokio, Ollama, LocalAI, AnythingLLM, SwarmUI, Invoke, Lemonade, LM Studio's `lms` CLI, Jan, Unsloth. The ComfyUI family, Fooocus and Krita AI Diffusion are GPL-3.0. Stability Matrix, Forge and textgen are AGPL-3.0. Open WebUI uses a custom license with a branding clause.

### Cited Findings

**License / activity snapshot (GitHub API, 2026-12-24)**

| Repo | License (SPDX) | Stars | Last push | Notes |
|---|---|---|---|---|
| pinokiocomputer/pinokio | MIT | 8,511 | 2026-11-25 | "AI Browser" — [GitHub](https://github.com/pinokiocomputer/pinokio) |
| lmstudio-ai/lms (LM Studio CLI) | MIT | 5,518 | 2026-12-23 | [GitHub](https://github.com/lmstudio-ai/lms) |
| ollama/ollama | MIT | 191,252 | 2026-12-24 | [GitHub](https://github.com/ollama/ollama) |
| janhq/jan | NOASSERTION (Apache-2.0 + attribution request) | 46,853 | 2026-11-23 | [GitHub](https://github.com/janhq/jan) |
| nomic-ai/gpt4all | MIT | 77,336 | 2025-05-27 | stale — [GitHub](https://github.com/nomic-ai/gpt4all) |
| mudler/LocalAI | MIT | 51,116 | 2026-12-24 | "Run any model - LLMs, vision, voice, image, video - on any hardware" — [GitHub](https://github.com/mudler/LocalAI) |
| Mintplex-Labs/anything-llm | MIT | 69,564 | 2026-12-24 | [GitHub](https://github.com/Mintplex-Labs/anything-llm) |
| Comfy-Org/ComfyUI | GPL-3.0 | 152,795 | 2026-12-24 | repo moved from comfyanonymous/ComfyUI — [GitHub](https://github.com/Comfy-Org/ComfyUI) |
| Comfy-Org/desktop | GPL-3.0 | 2,355 | archived | "[ARCHIVED] Superseded by Comfy-Org/Comfy-Desktop" — [GitHub](https://github.com/Comfy-Org/desktop) |
| Comfy-Org/ComfyUI-Manager | GPL-3.0 | 17,159 | 2026-12-24 | installs/removes custom nodes, "hub feature" — [GitHub](https://github.com/Comfy-Org/ComfyUI-Manager) |
| LykosAI/StabilityMatrix | AGPL-3.0 | 9,180 | 2026-12-12 | "Multi-Platform Package Manager for Stable Diffusion" — [GitHub](https://github.com/LykosAI/StabilityMatrix) |
| mcmonkeyprojects/SwarmUI | MIT | 4,919 | 2026-12-24 | [GitHub](https://github.com/mcmonkeyprojects/SwarmUI) |
| invoke-ai/InvokeAI | Apache-2.0 | 29,479 | 2026-12-24 | image + video generation — [GitHub](https://github.com/invoke-ai/InvokeAI) |
| lllyasviel/Fooocus | GPL-3.0 | 54,145 | 2025-12-01 | slowing — [GitHub](https://github.com/lllyasviel/Fooocus) |
| lllyasviel/stable-diffusion-webui-forge | AGPL-3.0 | 13,230 | 2025-07-31 | stale — [GitHub](https://github.com/lllyasviel/stable-diffusion-webui-forge) |
| open-webui/open-webui | NOASSERTION (custom "Open WebUI License") | 161,919 | 2026-12-24 | [GitHub](https://github.com/open-webui/open-webui) |
| oobabooga/textgen (formerly text-generation-webui) | AGPL-3.0 | 47,773 | 2026-08-17 | now "Open-source desktop app for local LLMs... OpenAI/Anthropic-compatible API" — [GitHub](https://github.com/oobabooga/text-generation-webui) |
| Acly/krita-ai-diffusion | GPL-3.0 | 11,102 | 2026-12-22 | [GitHub](https://github.com/Acly/krita-ai-diffusion) |
| lemonade-sdk/lemonade | Apache-2.0 | 6,512 | 2026-12-24 | "helps users discover and run local AI apps... GPUs and NPUs" — [GitHub](https://github.com/lemonade-sdk/lemonade) |
| microsoft/foundry-local | NOASSERTION | 17 | 2026-12-24 | [GitHub](https://github.com/microsoft/foundry-local) |
| NVIDIA/ChatRTX | NOASSERTION | 3,109 | archived | "developer reference project" for RAG on Windows with TensorRT-LLM — [GitHub](https://github.com/NVIDIA/ChatRTX) |
| unslothai/unsloth | Apache-2.0 | 85,087 | 2026-12-24 | "Run and train LLMs and diffusion models locally... GGUF, MLX... FLUX" — [GitHub](https://github.com/unslothai/unsloth) |

**Pinokio (closest analogue to "AI Store")**
- Describes itself as "a 1-click launcher for any open-source project". Scripts are "written in JSON syntax". The example uses `"method": "shell.run"` with `message`, `path` and `venv` params, and `uv pip install -r requirements.txt` — [Pinokio GitHub](https://github.com/pinokiocomputer/pinokio)
- By default commands run in a Pinokio-managed conda environment, with each app under `~/pinokio/api/<app>`. The `venv` attribute creates an app-local virtualenv. Conda/Homebrew/pip/npm binaries install inside `~/pinokio`. The README warns that "Scripts can run anything" — [Pinokio GitHub](https://github.com/pinokiocomputer/pinokio)
- Discover/verified model: publishers are personally verified, invited to the "Pinokio Factory" GitHub org, and the script repo is transferred there and "frozen". The admin reviews and tests before featuring and can delist or fix. Community scripts are not vetted the same way — [Pinokio GitHub](https://github.com/pinokiocomputer/pinokio); [search summary of README/review](https://www.linuxlinks.com/machine-learning-linux-pinokio-ai-browser/2/)
- A 2024 It's FOSS article said development had stalled for 9–10 months. That is now dated: the repo was pushed 2026-11-25, and a 2026 article reports v8.0.40 in July 2026 (version unverified) — [It's FOSS](https://itsfoss.com/install-ai-apps-pinokio-linux/); [pasqualepillitteri.it](https://pasqualepillitteri.it/en/news/9050/pinokio-ai-browser-install-guide)
- Third-party listings disagree on Pinokio's license (GPL-3.0 vs MIT). The GitHub API reports MIT — [Stork.ai](https://www.stork.ai/alternatives/pinokio); [GitHub](https://github.com/pinokiocomputer/pinokio)

**LM Studio**
- Free for home and work since 8 July 2025, when the separate commercial license was dropped — [LM Studio blog](https://www.lmstudio.ai/blog/free-for-work); [Simon Willison](https://simonwillison.net/2025/Jul/8/lm-studio-is-free-for-use-at-work/)
- The GUI app is not open source. The `lms` CLI, the core SDK and the inference-engine work are MIT — [ITmedia (Japanese)](https://atmarkit.itmedia.co.jp/ait/articles/2507/11/news087.html); the GitHub API confirms `lms` is MIT — [GitHub](https://github.com/lmstudio-ai/lms)
- App terms — [LM Studio App Terms](https://lmstudio.ai/app-terms)

**Ollama**
- MIT, around 191k stars, very active — [GitHub](https://github.com/ollama/ollama)
- Community criticisms. These are mostly blog/HN posts that repeat each other, so treat them as opinion:
  - Slow attribution of llama.cpp.
  - Slower than raw llama.cpp in community benchmarks (one cites 30 vs 52 tok/s on an RTX 5090 with Qwen3 Coder 32B).
  - Models are stored under hashed blob filenames, so other runtimes can't reuse them ("lock-in").
  - Sources disagree on whether Ollama still uses upstream llama.cpp or its own ggml-based engine.
  - Sources: [XDA](https://www.xda-developers.com/ollama-easiest-way-start-local-llms-worst-keep-running/); [sleepingrobots.com](https://sleepingrobots.com/dreams/stop-using-ollama/); [Hacker News thread](https://news.ycombinator.com/item?id=44746471); [jamilxt blog on r/LocalLLaMA thread](https://jamilxt.com/blog/1175-redditors-just-told-you-to-stop-using-ollama-heres-why-local-ai-tooling-got-serious)

**Jan**
- The root LICENSE moved from AGPL to Apache-2.0 (PR #5042). It adds a sentence that requests (but does not require) attribution, which is why GitHub shows NOASSERTION. PR #9250 aligns the package manifests — [Jan PR #9250](https://github.com/janhq/jan/pull/9250); [Jan LICENSE](https://github.com/janhq/jan/blob/main/LICENSE)
- Most-cited GPT4All replacement. Flow: "Download Jan, open it, click a model to install, and start chatting" — [Stork.ai](https://www.stork.ai/alternatives/pinokio); [greencube blog](https://blog.greencube.app/blog/gpt4all-alternatives)

**GPT4All**
- No release since v3.10.0 (Feb 2025). In Dec 2025 a Nomic co-founder wrote that the company is "working to formally put the app in non-maintained maintenance mode". Last push 2025-05-27 — [bestfreewebresources](https://www.bestfreewebresources.com/gpt4all-2026-still-maintained); [GitHub](https://github.com/nomic-ai/gpt4all)

**LocalAI**
- MIT. Multi-modal engine (LLM, vision, voice, image, video). It has a desktop app that recommends a model "for this machine" with an Install button — [GitHub](https://github.com/mudler/LocalAI); [localai.io](https://localai.io/); [Stork.ai](https://www.stork.ai/alternatives/pinokio)

**AnythingLLM**
- MIT, "local-first agent experience", actively maintained, and markets itself as the maintained GPT4All alternative — [GitHub](https://github.com/Mintplex-Labs/anything-llm); [anythingllm.com](https://anythingllm.com/alternatives/gpt4all)

**Msty**
- A directory lists Msty (Studio) as a desktop+web workspace for local and cloud LLMs, starting at $149/yr. Proprietary. Price is from a vendor-run comparison page — [infrabase/taku listing](https://taku.ai/blog/gpt4all-alternatives)

**Open WebUI**
- Custom "Open WebUI License": BSD-3-style plus a branding-protection clause from v0.6.6 (April/May 2025). You may rebrand only if ≤50 users access the deployment in a rolling 30 days; otherwise you need an enterprise license. Not retroactive to older code. Secondary sources say it would not be OSI-approved — [Open WebUI docs: License](https://docs.openwebui.com/license/); [wz-it.com](https://wz-it.com/en/blog/open-webui-license-branding-business/)

**ComfyUI / Desktop / Manager**
- ComfyUI is GPL-3.0 and is now at Comfy-Org/ComfyUI. The old Comfy-Org/desktop is archived, superseded by Comfy-Org/Comfy-Desktop. ComfyUI-Manager (GPL-3.0) installs, removes and toggles custom nodes and has a "hub" feature — [GitHub ComfyUI](https://github.com/Comfy-Org/ComfyUI); [GitHub desktop](https://github.com/Comfy-Org/desktop); [GitHub Manager](https://github.com/Comfy-Org/ComfyUI-Manager)
- One source claims Comfy Desktop is "AGPL 3.0 or later, with a commercial license available". This conflicts with the GPL-3.0 the API reports for the archived desktop repo — [localaiscout](https://localaiscout.com/install-comfyui/)

**Stability Matrix**
- Source is AGPL-3.0, but the official prebuilt binaries ship under the Lykos AI EULA. It installs and updates ComfyUI, Forge, reForge, InvokeAI and Fooocus variants with shared model folders, on Win10/11, Linux and Apple Silicon — [freakyjolly guide](https://freakyjolly.com/stability-matrix-guide/); [Stork.ai](https://www.stork.ai/alternatives/pinokio); [GitHub](https://github.com/LykosAI/StabilityMatrix)

**LynxHub**
- Free AGPL-3.0 manager for many local AI web UIs. Its repo URL could not be confirmed (the guessed repo returned 404) — [Stork.ai](https://www.stork.ai/alternatives/pinokio)

**Lemonade (AMD)**
- Open-source local AI server with OpenAI, Anthropic and Ollama API compatibility, targeting AMD NPUs, GPUs and CPUs. Single OpenAI-compatible endpoint (one guide says localhost:13305). Backends switch between Vulkan and ROCm — [AMD dev article 2026](https://amd.com/en/developer/resources/technical-articles/2026/lemonade-for-local-ai.html); [AMD playbook](https://developer.amd.com/playbooks/lemonade-getting-started); [dev.to guide](https://dev.to/jovan_chan_9500711396d4e6/amd-lemonade-local-llm-server-gpu-npu-inference-on-consumer-hardware-2026-guide-4d0c)
- Release history: 10.7 added NVIDIA CUDA support (June 2026). 11.5 completed "Lemonade Router" for policy-based routing to models (July 2026). 11.9 added a ROCm "HRX" backend (Sept 2026) — [Phoronix 10.7](https://phoronix.com/news/amd-lemonade-10.7-released); [Phoronix 11.5](https://phoronix.com/news/AMD-Lemonade-11.5); [Phoronix 11.9](https://www.phoronix.com/news/Lemonade-11.9-ROCm-HRx)

**Foundry Local (Microsoft)**
- GA on 9 April 2026. It downloads "hardware-appropriate models on first run" from a curated Foundry Catalog. On Windows it uses Windows ML to acquire hardware-matched execution-provider plugins from the OS/Windows Update — [Microsoft Foundry blog: GA](https://devblogs.microsoft.com/foundry/foundry-local-ga/)
- The runtime auto-detects hardware and picks the best execution provider per model, with CPU always available as fallback. EPs listed across the docs include CPU, WebGPU, CUDA, OpenVINO, NvTensorRTRTX, VitisAI and QNN. Docs are inconsistent on which are built in versus separately delivered — [MS Learn: What is Foundry Local](https://learn.microsoft.com/en-us/azure/foundry-local/what-is-foundry-local); [MS Learn: CLI reference](https://learn.microsoft.com/en-au/azure/foundry-local/reference/reference-cli)

**NVIDIA ChatRTX**
- The GitHub repo is archived and described as a "developer reference project" for RAG chatbots on Windows using TensorRT-LLM — [GitHub](https://github.com/NVIDIA/ChatRTX)

**Newer entrants (2025–2026)**
- **Unsloth Desktop:** Apache-2.0, run and train locally, beta — [desdelinux](https://blog.desdelinux.net/en/unsloth-desktop-ia/); [GitHub](https://github.com/unslothai/unsloth)
- **"Local AI Launcher":** a small app built on Ollama that detects hardware and recommends models. License and source unverified — [brixton-hub](https://brixton-hub.vercel.app/apps/local-ai-launcher)
- **Atomic Chat:** publishes 2026 guides on local image generators — [atomic.chat](https://atomic.chat/blog/guides/best-local-ai-image-generators)

### Inferences
- Reuse strategy:
  - **Free to embed or fork (keep notices):** MIT/Apache projects — Pinokio's script-runner ideas and code, Ollama, LocalAI, Lemonade, SwarmUI, Invoke, Jan, AnythingLLM, Unsloth.
  - **Spawn as separate processes, don't link:** GPL-3.0 (ComfyUI, Krita AI Diffusion, Fooocus) and AGPL-3.0 (Stability Matrix, Forge, textgen). Installing and launching these as separate programs, as Pinokio and Stability Matrix do, is generally considered "mere aggregation" and does not make AI Store GPL. Copying their code into AI Store would.
  - **Avoid embedding:** Open WebUI if you plan to rebrand it for more than 50 users, and LM Studio's GUI (proprietary).
- Pinokio's JSON script model (shell.run + per-app venv + conda) is the most relevant prior art for "auto-create environments". Its weaknesses map directly to AI Store's opportunity:
  - Arbitrary code execution: "scripts can run anything", and community scripts are unvetted.
  - A thin catalog UX with no reviews or hardware-fit scoring.
- Foundry Local's "detect hardware → pick execution provider → fetch the matching model variant" is the cleanest reference design for hardware-tier recommendations. Lemonade plays the same role for AMD NPUs.
- Stale or abandoned projects should be flagged as "unmaintained" in the catalog or avoided as dependencies: GPT4All, Forge, Fooocus (slowing), ChatRTX (archived).

### Gaps
- UNVERIFIED background knowledge (not re-checked this session):
  - **Tech stacks:** LM Studio is Electron; Jan is Tauri (Rust + TypeScript); Stability Matrix is C#/.NET with Avalonia; SwarmUI is a C#/.NET backend that runs ComfyUI as a backend; Invoke is Python + React; AnythingLLM is Node/Electron; Ollama is Go; Comfy Desktop is Electron with a uv-managed Python environment.
  - **Ollama Modelfile:** a Dockerfile-like format with FROM, PARAMETER, TEMPLATE, SYSTEM and ADAPTER, plus an OCI-style registry at ollama.com/library.
  - **ComfyUI-Manager registry:** custom-node-list.json and the registry.comfy.org registry.
  - **Stability Matrix:** detects the GPU vendor to choose a CUDA, ROCm, DirectML or CPU torch index.
- Reddit complaint threads (r/LocalLLaMA, r/StableDiffusion) could not be retrieved directly. Ollama criticism comes via blogs that summarize Reddit. Common complaints about Pinokio (disk bloat, broken installs after upstream updates, security of unvetted scripts) and Stability Matrix were not verified.
- Comfy-Desktop (the new repo), Msty's current license and pricing, NVIDIA AI Workbench's status, and Foundry Local's license (NOASSERTION; probably MIT or a Microsoft license) were not checked.
- Pinokio's hardware/GPU detection mechanism is not described in the README.

## 2. The gap "AI Store" can fill

### Takeaway
No existing app combines all of the following:
- A multi-modal catalog (LLM + image + video + voice + 3D).
- A store-style showcase with screenshots, video and user reviews.
- Hardware-tier "will it run" recommendations.
- A safe, declarative installer (rather than arbitrary scripts).
- A cross-model pipeline builder and an MCP endpoint.

Each competitor covers one or two of these.

### Cited Findings
- **Pinokio** is the only "any AI app" launcher, but scripts are executable code ("Scripts can run anything") and vetting is manual by one admin — [Pinokio GitHub](https://github.com/pinokiocomputer/pinokio)
- **Stability Matrix and LynxHub** focus on managing Stable Diffusion and web UIs only — [Stork.ai](https://www.stork.ai/alternatives/pinokio)
- **Foundry Local's** catalog is "intentionally curated" to small models tested on consumer hardware, so it is not a broad multi-modal catalog — [Foundry Local GA blog](https://devblogs.microsoft.com/foundry/foundry-local-ga/)
- **LocalAI** offers a "recommended for this machine" install for multi-modal models, the nearest overlap with hardware-tier recommendations — [Stork.ai](https://www.stork.ai/alternatives/pinokio); [LocalAI GitHub](https://github.com/mudler/LocalAI)
- **ComfyUI** is the de facto pipeline/graph engine for image and video. Its Manager provides node install and a hub — [ComfyUI-Manager GitHub](https://github.com/Comfy-Org/ComfyUI-Manager)
- **LLM runners** are judged on ease (Ollama, "easiest starting point") versus performance and lock-in, so community users value runtime transparency — [XDA](https://www.xda-developers.com/ollama-easiest-way-start-local-llms-worst-keep-running/); [openalternative](https://openalternative.co/blog/best-local-llm-tools)

### Inferences
- Differentiators to emphasize:
  1. A declarative per-model manifest instead of shell scripts: a pinned Python version, a wheel index chosen per GPU vendor (CUDA, ROCm, DirectML, MPS, CPU), file hashes, size, VRAM/RAM tiers and license metadata. This makes installs auditable and safer than Pinokio.
  2. A hardware-fit badge per model ("Runs great / OK / Too heavy"), computed from VRAM, RAM and NPU, in the style of Foundry Local's execution-provider selection.
  3. Store UX (screenshots, demo videos, ratings) that none of the runners have.
  4. Cross-modal pipelines (e.g. LLM → TTS → lip-sync). AI Store could delegate image/video graph execution to ComfyUI as a sidecar instead of rebuilding it.
  5. Exposing installed models through MCP and an OpenAI-compatible endpoint, as Lemonade and Ollama do for LLMs, extended to TTS and image models.
  6. Showing license badges and "unmaintained" flags. No competitor surfaces model-license risk prominently.
- Consider reusing existing runtimes as backends (llama.cpp/Ollama/Lemonade for LLMs, ComfyUI for diffusion) rather than writing per-model environments for all ~150 models.

### Gaps
- No quantitative market data (user counts, retention) on these apps was found. Stars are a proxy only.
- I did not find an existing app with user reviews or ratings for local models. Absence of evidence, not confirmed.

## 3. Hugging Face Hub: ToS, rate limits, gated models, download speed, mirrors

### Takeaway
Downloads count against per-IP (anonymous) or per-account 5-minute quotas. File "resolver" requests have the highest limits, so a desktop app that downloads with each user's own token, or anonymously from each user's own IP, will rarely hit limits. Gated models (FLUX.1-dev, Llama, Gemma) require the user to accept the license on HF with their own account and use their own token. `hf_xet` has replaced `hf_transfer`.

### Cited Findings
- **Rate limits (Sept 2025 table)**, calculated over 5-minute fixed windows, in the order resolvers / API / pages:
  - Anonymous (per IP): 3,000 / 500 / 100.
  - Free user: 5,000 / 1,000 / 200.
  - PRO: 12,000 / 2,500 / 400.
  - Team org: 20,000 / 3,000 / 400.
  - Anonymous and free figures are "subject to change"; org limits apply per member. Exceeding a quota returns HTTP 429.
  - (Column order is my reading of the search summary of the docs table. Verify on the live page.)
  - Sources: [HF Hub docs: Rate limits](https://huggingface.co/docs/hub/rate-limits); [HF forum 429](https://discuss.huggingface.co/t/getting-429-too-many-request/171288)
- **Enterprise:** a 50,000 resolver figure appears only in a third-party guide (unverified) — [fast.io](https://fast.io/resources/hugging-face-rate-limit/)
- **Gated models:** gated repos require "accepting conditions in a click-through form or approval by the Repository maintainers" — [HF Content Policy](https://huggingface.co/content-policy)
- **FLUX.1-dev:** gated. The user must accept the license on the model page and then use a valid token. A fine-grained, read-only token scoped to selected repos is recommended for third-party apps — [FLUX.1-dev model card](https://huggingface.co/black-forest-labs/FLUX.1-dev); [theneuralbase](https://theneuralbase.com/flux/learn/beginner/model-not-found-hub-access/); [flux-kontext-dev-app](https://github.com/UXVirtual/flux-kontext-dev-app)
- **Content Policy** is incorporated into HF's Terms of Service. Reported content is reviewed case-by-case — [HF Content Policy](https://huggingface.co/content-policy)
- **huggingface_hub v1.0:**
  - Fully adopts `hf_xet` for transfers, replacing `hf_transfer`. In 1.x, `HF_HUB_ENABLE_HF_TRANSFER` is a no-op.
  - The new `hf` CLI replaces `huggingface-cli`.
  - `HF_XET_HIGH_PERFORMANCE=1` uses all CPU cores; the default is throttled to protect UX.
  - Without `hf_xet` installed, the Hub falls back to plain HTTP.
  - HF claims 2–3x faster transfers "in some cases" (vendor claim).
  - Sources: [HF blog: huggingface_hub v1.0](https://huggingface.co/blog/huggingface-hub-v1); [HF docs: using Xet storage](https://huggingface.co/docs/hub/en/xet/using-xet-storage); [HF blog: from chunks to blocks](https://huggingface.co/blog/from-chunks-to-blocks); [huggingface_hub issue #4219](https://github.com/huggingface/huggingface_hub/issues/4219)
- **Known problems:** users report Xet downloads stalling (e.g. at ~90%). `HF_HUB_DISABLE_XET=1` falls back to HTTP (unofficial workaround) — [HF forum](https://discuss.huggingface.co/t/upload-speeds-extremely-slow-stalling-since-april-1st/174910); [xet-core issue #407](https://github.com/huggingface/xet-core/issues/407)

### Inferences
- **Architecture:** download on the user's machine directly from HF CDN URLs (`/resolve/<rev>/<file>`), pinned to a commit hash. Store weights in the standard HF cache (`~/.cache/huggingface/hub`) so other tools reuse them, avoiding Ollama-style lock-in complaints. Never proxy or redistribute weights through your own servers.
- **Gated models:** show a "Requires HF account + license acceptance" badge. Deep-link to the model page and let the user paste a fine-grained read token, stored in the OS keychain. Never ship a shared app token: it would pool every user under one account's rate limit and could breach the gating intent and the licenses.
- **Speed:** bundle `hf_xet`, offer a "fast download" toggle (`HF_XET_HIGH_PERFORMANCE`), support resume, and keep an HTTP fallback.
- **Metadata calls:** cache catalog metadata in your own static JSON so clients don't hit the HF API per browse (the API quota is the lowest).

### Gaps
- I did not read the full HF Terms of Service text (e.g. any clause on automated access or acting "on behalf of" users). No explicit HF clause permitting or forbidding third-party desktop apps downloading for users was found. Common practice (LM Studio, Ollama's HF integration, ComfyUI) suggests it is tolerated. Verify at huggingface.co/terms-of-service.
- Mirrors: the widely used `HF_ENDPOINT` override and the China mirror hf-mirror.com were not verified this session (UNVERIFIED). Their legal status for gated models is unclear. Do not use mirrors for gated or non-redistributable weights.
- Only the Sept-2025 rate-limit table was found. Check the live page for 2026 figures.

## 4. Legal: linking vs redistributing, disclaimers, model licenses, deepfake/voice-cloning law, content safety

### Takeaway
Linking to HF and having users download weights themselves is far lower-risk than rehosting them. Model licenses still bind the user, and some bind the app too: Llama and Gemma licenses require passing along terms and acceptable-use policies when distributing. Many popular voice-cloning and image models are non-commercial (XTTS-v2, F5-TTS weights, FLUX.1-dev). A free, non-commercial app is compatible with them but must surface them.

Three regulatory regimes matter for voice cloning and face animation:
- **EU AI Act Art. 50:** deepfake disclosure and machine-readable marking, applicable since 2 Aug 2026.
- **India IT Amendment Rules 2026:** SGI labelling, in force 20 Feb 2026.
- **US:** the TAKE IT DOWN Act (federal law), Tennessee's ELVIS Act and other state laws. The NO FAKES Act is still pending.

### Cited Findings

**Model licenses**
- **FLUX.1-dev:** "FLUX.1 [dev] Non-Commercial License". The model card says outputs may be used commercially; another reading says you may sell outputs but not run the model for revenue (conflict). On termination you must cease use and Distribution of the model and derivatives. FLUX.1 [schnell] is Apache-2.0 — [FLUX.1-dev model card](https://huggingface.co/black-forest-labs/FLUX.1-dev); [InvokeAI flux_dev LICENSE.md](https://huggingface.co/InvokeAI/flux_dev/blob/main/LICENSE.md); [agentgid](https://agentgid.com/models/open/black-forest-labs-flux-1-dev/)
- **Llama community licenses:**
  - Licensees with more than 700M MAU must request a license from Meta.
  - Distributors must provide a copy of the agreement and keep a "Notice" attribution file.
  - Llama 3 requires "Built with Meta Llama 3" to be displayed, and a "Llama 3" prefix on derivative model names.
  - Use is subject to the Acceptable Use Policy, incorporated by reference.
  - Sources: [Llama 4 license](https://developer.meta.com/ai/llama4/license/); [Llama 3 license](https://developer.meta.com/ai/llama3/license/); [Llama 3.1 LICENSE](https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_1/LICENSE); [Llama 2 license](https://ai.meta.com/llama/license/)
- **XTTS-v2:** Coqui Public Model License 1.0.0, non-commercial use of the model *and its outputs*. A blog claims Coqui shut down in Jan 2024, so no commercial license is obtainable (single source) — [coqui/XTTS-v2 LICENSE](https://huggingface.co/coqui/XTTS-v2/commits/v2.0.3/LICENSE.txt); [localaimaster](https://localaimaster.com/blog/xtts-coqui-commercial-license)
- **F5-TTS:** code is MIT, but released checkpoints are CC-BY-NC-4.0 (trained on Emilia data) — [promptquorum](https://www.promptquorum.com/power-local-llm/local-tts-voice-cloning-piper-coqui-xtts); [Medium TTS license overview](https://medium.com/@warisruzi/choosing-the-right-license-for-text-to-speech-what-every-builder-should-know-d72eb212b421)
- "Free to download is not free to ship": a model-license check is needed before distribution — [vision-studio-x](https://vision-studio-x.com/blog/free-to-download-not-free-to-ship/)

**EU AI Act Article 50**
- Art. 50(2) (provider marking of synthetic content, machine-readable) and 50(4) (deployer disclosure of deepfakes) apply from 2 Aug 2026 — [EC FAQ: Code of Practice](https://digital-strategy.ec.europa.eu/en/faqs/code-practice-transparency-ai-generated-content); [Orrick Aug 2026](https://www.orrick.com/en/Insights/2026/08/EU-AI-Act-Transparency-OBLIGATIONS-for-AI-Generated-Content-Article-50)
- The Code of Practice on Transparency of AI-Generated Content is voluntary and not conclusive evidence of compliance:
  - Section 1 covers provider marking and detection.
  - Section 2 covers deployer labelling.
  - Annex I offers an optional EU icon.
  - Sources: [EC Code of Practice page](https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content); [DLA Piper](https://www.dlapiper.com/en-at/insights/publications/2026/07/what-the-eus-new-code-of-practice-means); [Bundesnetzagentur](https://bundesnetzagentur.de/EN/Areas/Digitalisation/AI/04_Transparency/code_of_practice/start.html)
- Generative systems placed on the market before 2 Aug 2026 have until 2 Dec 2026 for compliance (transitional period, Digital Omnibus); deployer duties applied from 2 Aug 2026 — [Orrick](https://www.orrick.com/en/Insights/2026/08/EU-AI-Act-Transparency-OBLIGATIONS-for-AI-Generated-Content-Article-50)

**India**
- IT (Intermediary Guidelines and Digital Media Ethics Code) Amendment Rules 2026: notified 10 Feb 2026, in force 20 Feb 2026.
- Defines "synthetically generated information" (Rule 2(1)(wa)): audio, visual or AV content artificially created or altered to appear real.
- Requires prominent labels and metadata.
- Intermediaries that enable SGI creation must obtain user declarations and deploy technical verification measures.
- Takedown timelines are faster.
- Sources: [Bar & Bench](https://www.barandbench.com/news/law-policy/centre-amends-it-rules-to-regulate-ai-generated-content-takedown-timelines-reduced); [Nishith Desai](https://www.nishithdesai.com/research-and-articles/hotline/technology-law-analysis/deepfakes-disclosure-and-due-diligence-unpacking-indias-sgi-amendments-15532); [Chambers](https://chambers.com/articles/who-must-label-ai-content-in-india-it-rules-2026); [Business Today](https://www.businesstoday.in/technology/story/govt-tightens-rules-on-ai-generated-content-mandates-labels-and-faster-takedowns-515505-2026-02-10)

**United States**
- **TAKE IT DOWN Act (Pub. L. 119-12):** enacted federal law that criminalizes publishing non-consensual intimate deepfakes. Platforms must remove them within 48 hours of notice — [recordinglaw tracker](https://www.recordinglaw.com/us-laws/deepfake-laws/federal-deepfake-bills/); [govinfo CRI](https://www.govinfo.gov/content/pkg/CRI-2025/html/CRI-2025-TOOLS-TO-ADDRESS-KNOWN-EXPLOITATIO-6AFDEB.htm)
- **NO FAKES Act 2026 (S. 4591 / H.R. 8915):** reintroduced 20 May 2026 and advanced unanimously by Senate Judiciary on 22 June 2026 (some sources say 18 June). On the Senate calendar with no floor vote as of Nov 2026; not law. It would create a federal right over voice and likeness, with liability for unauthorized digital replicas — [Holland & Knight](https://hklaw.com/en/insights/publications/2026/06/senate-judiciary-committee-advances-legislation-to-protect-name); [Manatt](https://www.manatt.com/insights/newsletters/client-alert/congress-reintroduces-the-no-fakes-act-what-s-new-in-the-2026-bill); [Sen. Blackburn](https://www.blackburn.senate.gov/2026/6/blackburn-coons-bipartisan-bill-to-protect-individuals-and-creators-from-deepfakes-passes-senate-judiciary-committee); [ByteBack Law](https://www.bytebacklaw.com/2026/08/a-federal-shift-in-ai-and-the-right-of-publicity-no-fakes-act-advances-in-congress/)
- **Tennessee ELVIS Act (Mar 2024):** first state law protecting voice and likeness from unauthorized AI replicas. Likely preserved under NO FAKES' carve-out for pre-2025 state laws. New York S.8420A is also mentioned — [ByteBack Law](https://www.bytebacklaw.com/2026/08/a-federal-shift-in-ai-and-the-right-of-publicity-no-fakes-act-advances-in-congress/)

**Platform norms and safeguards**
- HF's content policy prohibits non-consensual sexual content and harassment. An HF co-founder said impersonation without consent violates HF terms — [HF Content Policy](https://huggingface.co/content-policy); [404 Media](https://404media.co/hugging-face-removes-singing-ai-models-of-xi-but-not-of-biden)
- Enforcement criticism: 404 Media found around 5,000 non-consensual models of real people re-uploaded to HF; an OECD AI incident (July 2026) cites HF models used for non-consensual deepfake nudes — [404 Media](https://404media.co/hugging-face-is-hosting-5-000-nonconsensual-ai-models-of-real-people); [OECD.AI incident](https://oecd.ai/en/incidents/2026-07-28-3f8c)
- **HF's "voice consent gate":** the target speaker must say a generated consent phrase before cloning — [HF blog: Voice Cloning with Consent](https://huggingface.co/blog/voice-consent-gate)
- **ElevenLabs "No-Go Voices":** blocks cloning of political candidates and other high-risk voices (an industry example of a safeguard) — [ElevenLabs help](https://elevenlabs.io/docs/help-center/legal/what-are-no-go-voices)

### Inferences
- **Linking vs redistributing:** linking to the HF repo, with the user downloading directly from HF under their own account, means AI Store does not "Distribute" the weights. That avoids most redistribution duties (Llama Notice and "Built with" requirements, FLUX distribution terms). Mirroring or bundling weights on a CDN or GitHub Releases would trigger them and could breach non-redistributable licenses.
- **Even when only linking:**
  1. Show each model's license badge (Apache/MIT/OpenRAIL/Llama/Gemma/FLUX-NC/CC-BY-NC/CPML) and an "outputs non-commercial" warning where applicable (XTTS-v2, F5-TTS).
  2. Require click-through acceptance of the upstream license and acceptable-use policy (AUP) at install.
  3. Ship a NOTICE/"third-party licenses" screen.
- **Disclaimers:** "Not affiliated with model authors; models are provided by third parties under their own licenses; user is responsible for lawful use; no warranty." Disclaimers reduce but do not remove liability, especially for features built specifically for voice cloning or face animation. That is an inference, not legal advice; get local counsel.
- **Voice Studio / face-animation safeguards:**
  - A consent gate in the style of HF's voice consent gate: record a consent phrase, or tick a self-attestation box for one's own voice.
  - Block or flag cloning of known public figures (No-Go list).
  - Automatically embed audible or inaudible watermarks and C2PA/metadata in outputs, plus a visible "AI-generated" label option. This matches EU Art. 50(2)/(4) and India SGI labelling.
  - No NSFW face-swap pipelines.
  - Keep a local log of consent records.
  - Refuse to list models whose primary purpose is non-consensual intimate imagery.
- **EU and India exposure:** whether a free, offline desktop tool is a "provider" or "deployer" under Art. 50, or an "intermediary" under India's IT Rules, is debatable. AI Store likely counts as a provider of the system that integrates generative models, so building in marking by default is the safer design.

### Gaps
- Gemma Terms of Use and Prohibited Use Policy (flow-down of use restrictions, the "Gemma" naming requirement) were not retrieved. UNVERIFIED: Gemma terms require passing use restrictions to downstream users and allow Google to restrict use remotely.
- OpenRAIL / CreativeML OpenRAIL-M behavioral-use clauses (flow-down of use restrictions to recipients) were not retrieved this session (UNVERIFIED).
- Exact Indian takedown deadlines (reported as shortened) and whether a downloadable offline tool counts as an "intermediary" are unclear.
- Other US state laws (California AB 2602/2655/AB 853 AI Transparency Act, Texas, New York digital-replica law S.8420A) were not checked in detail.
- Gaps on the specific FLUX.1-dev redistribution clause wording.
- None of the above is legal advice; the findings are research notes.

## 5. Reviews, ratings and screenshot/video showcase without running servers

### Takeaway
A fully static design is feasible:
- A Git-hosted catalog (JSON/YAML manifests in a GitHub repo, served via GitHub Pages or raw/CDN).
- Media hosted on GitHub Releases/Pages or HF.
- Reviews and ratings via GitHub Discussions (giscus) or HF Discussions on a per-model repo.

The cost is that reviewers need a GitHub or HF account.

### Cited Findings
- Giscus is "a comments system powered by GitHub Discussions" with emoji reactions:
  - No backend or database: the page embeds a script tag.
  - Requires a public repo with Discussions enabled and the giscus app installed.
  - Commenters authorize via GitHub OAuth or post directly on the Discussion.
  - Moderation uses GitHub tools (lock, hide, delete, pin).
  - Threads are mapped by URL, pathname or title via the Discussions search API.
  - Caveat: still under active development, and the API may change.
  - Sources: [giscus GitHub](https://github.com/giscus/giscus); [giscus.app](https://giscus.app/); [aaronmedina-dev blog](https://aaronmedina-dev.github.io/blog/posts/adding-comments-reactions-github-pages-giscus)
- GitHub Discussions can also be used as a chat/data backend — [freeCodeCamp](https://www.freecodecamp.org/news/github-discussions-as-chat-system/)
- HF hub API calls (needed to read HF discussions or likes) are rate-limited at 500 per 5 min for anonymous users and 1,000 for free users — [HF rate limits](https://huggingface.co/docs/hub/rate-limits)

### Inferences
- **Recommended static architecture:**
  1. `catalog/` GitHub repo, one manifest per model. Fields: id, HF repo + pinned revision + file list + sha256, license, gated flag, modality, VRAM/RAM tiers per quant, install recipe ID, screenshots and video URLs, tags.
  2. CI builds a single `catalog.json` (plus an ETag) published to GitHub Pages or jsDelivr. The app fetches it once a day and caches it offline.
  3. Screenshots and short MP4/WebM demos go in the repo or GitHub Releases (watch repo size limits). Alternatively host them in a public HF dataset repo or use HF Spaces as a live demo link.
  4. Reviews: one GitHub Discussion per model in a "Reviews" category, embedded with giscus in the app's webview. Star rating can be approximated by reactions (👍/👎) or a structured review template parsed by a scheduled GitHub Action. The Action aggregates ratings into `ratings.json` committed back to the repo, so clients read aggregates without hitting the GitHub API.
  5. Optional anonymous telemetry ("worked on my GPU X") via GitHub Issues forms or an issue template, aggregated by the same Action into "known-good hardware" stats. This feeds hardware-tier recommendations.
- Pinokio's "frozen repo in an org" model is a useful pattern for vetting community-submitted recipes: PRs into the catalog repo with CODEOWNERS review.
- **Trade-offs:** requiring a GitHub account limits review volume and is open to brigading. Rate-limit GitHub API reads by caching aggregates. Anything served from Pages/CDN is public.

### Gaps
- No existing local-AI app using giscus or Discussions for model reviews was found to cite as precedent.
- GitHub Pages and Releases bandwidth and size limits, and jsDelivr's large-file limits, were not verified this session (UNVERIFIED: Pages ~1 GB site / soft 100 GB per month bandwidth; files over 100 MB blocked in git).
- HF Discussions/community API terms for embedding were not checked.

# Technical Architecture for "AI Store" (offline model store, Windows-first), as of Dec 2026

Scope note: about 21 searches and fetches were run on 2026-12-24. Items marked **[unverified]** come from background knowledge or a single secondary source and could not be checked against a primary source in this session. Version numbers move quickly, so re-check them at build time.

---

## 1. Hardware detection and tiering (Eco / Balanced / High / Max, plus per-model verdicts)

### Takeaway
On Windows, take VRAM from DXGI (`DXGI_ADAPTER_DESC.DedicatedVideoMemory`), never from WMI `Win32_VideoController.AdapterRAM`, which is 32-bit and caps at about 4 GB. Add NVML for NVIDIA details (driver/CUDA version, compute capability, free VRAM). Give verdicts from a simple memory model: weights at the chosen quant + KV cache at the target context + runtime overhead, compared against free VRAM, then against VRAM+RAM for offload ("runs slow").

### Cited Findings
- WMI `AdapterRAM` is a 32-bit unsigned value and is truncated near 4 GB. An RTX 5090 user saw apps read "4095MB" while DxDiag showed 32 GB — [Adobe community](https://community.adobe.com/questions-671/adobe-apps-incorrectly-detect-only-4gb-vram-on-rtx-5090-897228); [windowsforum guide](https://windowsforum.com/threads/how-to-find-vram-on-windows-11-4-simple-ways-to-check-gpu-memory.401428/) (secondary).
- Microsoft defines graphics memory via `DXGI_ADAPTER_DESC` fields (DedicatedVideoMemory, DedicatedSystemMemory, SharedSystemMemory). Total = dedicated + dedicated-system + shared system memory, so use the *dedicated* field for discrete VRAM — [Microsoft Learn: Calculating graphics memory](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/calculating-graphics-memory).
- A registry fallback `HardwareInformation.qwMemorySize` (64-bit) is suggested by a secondary guide — [windowsforum](https://windowsforum.com/threads/how-to-find-vram-on-windows-11-4-simple-ways-to-check-gpu-memory.401428/) **[unverified on all drivers]**.
- The memory Windows reports for Intel iGPUs depends on system RAM, BIOS and OEM settings (shared memory) — [Intel support](https://www.intel.com/content/www/us/en/support/articles/000041253.html).
- uv already does GPU detection for torch selection: `--torch-backend=auto` "checks the installed CUDA driver, AMD GPU version, and Intel GPU presence" and falls back to CPU — [uv PyTorch guide](https://docs.astral.sh/uv/guides/integration/pytorch/).
- LLM weight memory ≈ P × (bits/8) × (1 + overhead), with overhead typically 10–30%. Real GGUF files are larger than the raw bit math because of block scales and metadata. Estimates for 70B Q4_K_M vary (~38.5–42 GB) — [Modular handbook](https://handbook.modular.com/getting-started/calculating-gpu-memory-for-llms/); [Flavio Copes](https://flaviocopes.com/llm-vram-requirements/).
- KV cache = 2 × n_layers × n_kv_heads × head_dim × context × bytes/elem. With GQA, use the KV head count (e.g., Llama 3.1 70B has 64 query heads and 8 KV heads, so 8× less than MHA). FP8/q8 KV halves it — [dev.to KV calculator](https://dev.to/jagmarques/kv-cache-memory-calculator-how-much-does-your-llm-actually-use-85n); [Modular handbook](https://handbook.modular.com/getting-started/calculating-gpu-memory-for-llms/). Note: published tables disagree. A worked check gives Llama-3-70B FP16 KV ≈ 0.33 MB/token ≈ 1.3 GB at 4K, while one table says 5 GB, so compute from config.json rather than copying tables.
- Ollama's estimator reads GGUF header values and adds compute-buffer terms beyond the KV cache — [Flavio Copes summary](https://flaviocopes.com/llm-vram-requirements/) (secondary).
- Diffusion offload options and their costs: `enable_model_cpu_offload` (whole components, faster, smaller savings), `enable_sequential_cpu_offload` ("extremely slow"), group offloading (block/leaf level; `use_stream=True` overlaps transfer but needs about 2× model size in CPU RAM; can offload to disk), layerwise fp8 storage casting, VAE tiling/slicing — [diffusers memory docs (v0.43)](https://huggingface.co/docs/diffusers/optimization/memory).

### Inferences
- Detection stack (Windows-first). **[library versions unverified]**
  - NVIDIA: `nvidia-ml-py` (the official NVML binding; the `pynvml` module name) for name, total/free VRAM, driver version, CUDA driver version (`nvmlSystemGetCudaDriverVersion`) and compute capability. Fall back to parsing `nvidia-smi --query-gpu=... --format=csv`.
  - All vendors on Windows: DXGI `IDXGIFactory1::EnumAdapters1` → DedicatedVideoMemory plus VendorId (0x10DE NVIDIA, 0x1002 AMD, 0x8086 Intel). In Rust use the `windows` crate. In Python use `comtypes`/ctypes. `wgpu` adapter info gives vendor/backend but not reliable VRAM size.
  - AMD: `amd-smi`/`rocm-smi` on Linux. On Windows, DXGI is the practical path; ADLX is the native SDK.
  - Apple: `sysctl hw.memsize` + `hw.optional.arm64`. Treat unified memory as VRAM at about 65–75% of RAM, the macOS default GPU wired limit **[unverified figure]**.
  - CPU: `py-cpuinfo` flags (`avx2`, `avx512f`, `amx`). Rust: `std::is_x86_feature_detected!`.
  - RAM/disk: `psutil.virtual_memory()`, `psutil.disk_usage(model_dir)`. Rust: `sysinfo` crate. Node: `systeminformation`.
  - GPUtil is unmaintained and NVIDIA-only. Avoid it **[unverified maintenance status]**.
- Suggested tiers (heuristic, tune empirically): **Eco** = CPU-only or iGPU / <6 GB VRAM / ≤16 GB RAM. **Balanced** = 8–12 GB VRAM. **High** = 16–24 GB. **Max** = ≥32 GB VRAM or Apple ≥64 GB unified. The CUDA driver version decides cu126 vs cu130 wheels. Compute capability ≥ 12.0 (RTX 50 / Blackwell) needs cu128+ builds.
- Verdict function per model × quant: `need = weights + kv(ctx) + overhead(~0.5–1.5 GB)`. **can run** if need ≤ 0.9 × free VRAM. **runs slow** if need ≤ free VRAM + 0.7 × free RAM (llama.cpp partial `-ngl` offload or diffusers offload). Otherwise **cannot run**. Ship per-model measured numbers in the catalog to override the formula.

### Gaps
- No primary-source check of current `nvidia-ml-py`, `py-cpuinfo`, ADLX or `amd-smi` Windows status.
- No benchmark source for how slow "slow" is with partial GPU offload on Windows.

---

## 2. Environment auto-setup (uv vs conda vs pixi, PyTorch wheels, Windows build pain)

### Takeaway
Use a **bundled, app-managed `uv` binary** plus uv-managed python-build-standalone interpreters. Create **one venv per model/app recipe**. uv's global cache hardlinks/clones files, so torch is downloaded once. Pin torch indexes explicitly. Ship prebuilt wheels for flash-attn, SageAttention and triton-windows rather than compiling on users' machines. This is what ComfyUI Desktop, Stability Matrix and Pinokio have converged on.

### Cited Findings
- PyTorch indexes: `whl/cpu`, `whl/cu118|cu126|cu128|cu130`, `whl/rocm7.2`, `whl/xpu`. Versions carry a local tag (e.g. `2.11.0+cu130`). Use explicit indexes in pyproject with platform markers. CUDA covers Linux and Windows only (no macOS). The uv examples put ROCm on Linux only. XPU needs `triton-xpu` from the same index — [uv PyTorch guide](https://docs.astral.sh/uv/guides/integration/pytorch/).
- `--torch-backend=auto` / `UV_TORCH_BACKEND=auto` works **only with `uv pip`**, not `uv lock/sync/run` — [uv PyTorch guide](https://docs.astral.sh/uv/guides/integration/pytorch/); [pydevtools handbook](https://pydevtools.com/handbook/how-to/how-to-install-pytorch-with-uv/).
- Astral runs GPU wheel indexes for compiled extensions such as flash-attn, e.g. `https://wheels.astral.sh/simple/cu128/`, with local versions like `+cu.12.8.torch.2.11` — [uv PyTorch guide](https://docs.astral.sh/uv/guides/integration/pytorch/).
- PyTorch 2.13 (blog dated July 2026): CUDA 13.0 is the default build. **CUDA 12.8/12.9 builds were removed.** ptxas is no longer bundled in cu13. Triton is pinned to 3.7.1. Python 3.15 wheels are Linux-only. ROCm gfx1100/gfx1151 are promoted to stable in AOTriton. XPU telemetry APIs were added. `torch.load` reads safetensors natively — [PyTorch 2.13 blog](https://pytorch.org/blog/pytorch-2-13-release/).
- PyTorch 2.10 (Jan 2026) shipped CUDA 12.6/12.8/13.0 for Windows x86 and "wheel variants", and improved ROCm-on-Windows support. Official Windows ROCm wheels were not confirmed — [PyTorch dev-discuss: wheel variants 2.10](https://dev-discuss.pytorch.org/t/wheel-variants-for-pytorch-release-2-10-published/3305); [Phoronix](https://phoronix.com/news/pytorch-2.10-released).
- ComfyUI Desktop: an Electron app that uses uv to install Python dependencies on first start, then launches the ComfyUI server. It bundles ComfyUI, ComfyUI-Manager and a relocatable Python. Known failure modes: ending up with **CPU-only torch on an NVIDIA box** (users fixed it by reinstalling from cu128), and uv creating `.venv` relative to the working directory. It offers mirror settings because many users can't reach GitHub or PyPI — [Comfy-Org/desktop](https://github.com/Comfy-Org/desktop); [forum: CPU torch](https://forum.comfy.org/t/windows-desktop-v0-8-27-would-not-start-on-my-custom-amd-nvidia-pc/4360); [Comfy blog](https://blog.comfy.org/p/easy-installation-in-desktop).
- Stability Matrix bundles and manages its own `uv.exe` (2.15.6 ships uv 0.9.30 and overwrites uv.exe on startup). One reported break: installs failed when a system Python was modified outside the app — [StabilityMatrix #1596](https://github.com/LykosAI/StabilityMatrix/issues/1596) (user analysis).
- Pinokio: per-app `install.js`/`start.js` scripts made of `shell.run` steps with a `venv` param (e.g. `uv pip install -r requirements.txt`). Shared binaries (Python, Node, ffmpeg, conda/miniforge, uv) live in `~/pinokio/bin`, and apps in `~/pinokio/api`. uv has been the native Python package manager since Pinokio 3.0, and a log shows uv 0.11.23 inside miniforge — [pinokio README](https://github.com/pinokiocomputer/pinokio); [example install.js](https://huggingface.co/tonyshark/FLUX.1-dev/blob/main/install.js); [Pinokio guide 2026](https://pasqualepillitteri.it/en/news/9050/pinokio-ai-browser-install-guide) (secondary).
- uv on PyPI is at least 0.12.6 — [PyPI uv 0.12.6](https://pypi.org/project/uv/0.12.6/). uv downloads a managed Python if none is present — [python-build-standalone docs](https://docs.astral.sh/python-build-standalone/running/).
- Windows attention kernels: there is no official Triton or SageAttention for Windows. The community `triton-windows` (woct0rdho) repo was archived on 2026-02-18, with development moved under triton-lang. pip `triton-windows` still works, with builds up to 3.8.0.post29 seen on piwheels. SageAttention needs a manually chosen wheel matching torch/CUDA/Python (e.g. `v2.2.0-windows.post4/5`, `cu128torch2.9.0andhigher`, `cp39-abi3`). Plain `pip install sageattention` pulls v1 — [triton-windows](https://github.com/woct0rdho/triton-windows); [piwheels](https://www.piwheels.org/project/triton-windows/); [Install-SageAttention guide](https://github.com/Justify87/Install-SageAttention-Windows-Comfyui); [wikiwiki](https://wikiwiki.jp/sd_toshiaki/SageAttention) (community sources; pins conflict).
- LM Studio avoids Python entirely. It ships hot-swappable "LM Runtimes" (llama.cpp CPU/CUDA/Vulkan/ROCm/Metal, MLX) as versioned "Runtime Extension Packs", with LRU auto-deletion of old packs since 0.3.16 — [LM Studio 0.3.16](https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.16); [LM Studio changelog](https://lmstudio.ai/changelog).

### Inferences
- **Recommendation:** bundle `uv.exe` (pin it, and own updates as Stability Matrix does). Install python-build-standalone 3.12 via `uv python install`, avoiding 3.13t/3.15. Run each recipe as `uv venv envs/<recipe-hash>` + `uv pip install --torch-backend=<detected>`, or a locked `pyproject.toml` with explicit indexes for reproducibility. Set `UV_CACHE_DIR` under the app's data dir on the **same volume** as envs so hardlinks work (cross-volume falls back to copies). Never touch system Python, and run with `UV_PYTHON_PREFERENCE=only-managed`.
- **Envs per recipe, not per model:** key envs by a hash of (python version, torch backend, requirements lock). Many models (all diffusers models, all transformers ASR) can share one env. The uv cache dedups torch (~2.5–4 GB) across the rest.
- Conda/micromamba/pixi are only worth adding if a recipe needs non-PyPI binaries (e.g., specific CUDA toolkit or ffmpeg builds). Pixi (also uv-based for PyPI) is the cleaner choice if that happens. Pinokio carries miniforge mostly for that reason.
- After install, verify with `python -c "import torch; print(torch.cuda.is_available(), torch.version.cuda)"`. Auto-reinstall from the correct index on mismatch. This addresses ComfyUI Desktop's most common bug.
- Torch backend choice from detected hardware: NVIDIA → `cu130` if the driver supports CUDA 13 (driver ≥ ~580 **[unverified]**), else `cu126`. AMD on Windows → prefer non-PyTorch runtimes (llama.cpp Vulkan/ROCm, ONNX Runtime DirectML) because Windows ROCm PyTorch is still maturing. Intel Arc → `xpu`. Mac → default PyPI (MPS). No GPU → `cpu`.
- Ship portable Git (MinGit) and ffmpeg (gyan.dev/BtbN builds) in an app `bin/` like Pinokio. Avoid requiring MSVC Build Tools or the CUDA Toolkit: catalog recipes should allow only wheels (`--only-binary :all:` where possible). Since cu13 torch no longer bundles ptxas, torch.compile/Triton paths on Windows may need extra care **[inference]**.

### Gaps
- Official Windows ROCm PyTorch wheel status in Dec 2026 is unconfirmed. PyTorch 2.14 (possibly released ~Oct 2026) was not checked.
- Exact current uv version in Dec 2026 is not confirmed; ≥0.12.6 is known.
- Stability Matrix's full install architecture (its embedded Python source) was not documented in primary sources found.

---

## 3. Inference runtimes: which for which category

### Takeaway
Minimize Python. Use **llama.cpp `llama-server` (native binaries, router mode)** for all LLM/VLM GGUF work. Use native C++ runtimes (whisper.cpp / sherpa-onnx, stable-diffusion.cpp) where they cover the model. Reserve **uv-managed Python envs** for diffusers/transformers/ComfyUI models that have no native port. Use MLX on Mac and vLLM only on Linux servers.

### Cited Findings
- The latest llama.cpp release on 2026-12-24 is **b13683**. Windows assets: CPU (x64/arm64), **CUDA 12.4** and **CUDA 13.5** builds (with separate cudart DLL zips), **Vulkan**, **SYCL** (Intel), **OpenVINO 2026.5.1**, a ROCm/HIP build labeled "ROCm 10.0" **[label as reported; unverified]**, and arm64 Adreno OpenCL. Linux adds CUDA 12.8/13.5, Vulkan and SYCL. macOS ships an arm64 Metal build — [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases).
- llama-server **router mode** hosts multiple models, each in its own child process, routed by model name, with load/unload without restarting. Flags: `--models-max`, `--models-autoload/--no-models-autoload`, plus an unload-all endpoint. A reported race in `unload_lru()` can exceed `models_max` under concurrency — [DeepWiki router mode](https://deepwiki.com/ggml-org/llama.cpp/6.3-router-mode-and-model-management); [glukhov.org](https://glukhov.org/llm-hosting/llama-cpp/llama-server-router-mode/); [issue #20137](https://github.com/ggml-org/llama.cpp/issues/20137).
- Ollama: Windows docs list ROCm v7/HIP7 drivers or a Vulkan-capable Radeon driver for AMD. Ollama's June 2026 GGUF blog says Vulkan is now on by default for AMD/Intel. A Windows guide on 0.30.6 says it is built in but off by default and iGPUs are excluded unless a variable is set — [Ollama GPU docs](https://docs.ollama.com/gpu); [Ollama GGUF blog](https://ollama.com/blog/gguf); [administrator.de](https://administrator.de/tutorial/ollama-amd-radeon-890m-gpu-beschleunigung-ryzen-ai-678152.html) (these **conflict**).
- Vulkan on Intel Arrow Lake iGPU produced garbage/crashes in a Feb 2026 llama.cpp issue (Linux) — [llama.cpp #19327](https://github.com/ggml-org/llama.cpp/issues/19327).
- LM Studio uses the same split: a llama.cpp engine per backend plus an MLX engine on Apple Silicon — [LM Studio MLX](https://lmstudio.ai/mlx); [changelog](https://lmstudio.ai/changelog).
- Diffusers supports FlashAttention, xFormers and SageAttention through `set_attention_backend()` — [diffusers memory docs](https://huggingface.co/docs/diffusers/optimization/memory).

### Inferences (runtime map; items without links are background knowledge, **[unverified versions]**)
| Category | Primary (Windows) | Alt / Mac / Linux | Python needed? |
|---|---|---|---|
| LLM / VLM chat, tool calling | llama-server (CUDA 13.5 / Vulkan / SYCL builds chosen by detector) | MLX-LM on Mac; vLLM/SGLang Linux-only for High/Max | No |
| Embeddings / rerankers | llama-server `--embedding` / rerank | ONNX Runtime | No |
| ASR (speech-to-text) | whisper.cpp (CUDA/Vulkan) or sherpa-onnx | faster-whisper (CTranslate2) | Optional |
| TTS | sherpa-onnx (Piper/Kokoro-class ONNX models) | Python envs for newer TTS models | Often |
| Image gen | ComfyUI headless (`/prompt`, websocket progress) in one shared uv env, or diffusers | stable-diffusion.cpp for SD/SDXL/Flux GGUF without Python | Yes (ComfyUI) / No (sd.cpp) |
| Video gen, 3D | ComfyUI or per-model diffusers env | — | Yes |
| CV (detection, upscaling, background removal) | ONNX Runtime (DirectML EP on any Windows GPU; CUDA EP) | OpenVINO on Intel; CoreML EP on Mac | No |
| Translation | CTranslate2 / llama.cpp | — | Optional |
- Using **ComfyUI as a backend** gives broad image/video/3D coverage. The cost is custom-node dependency sprawl, so pin a curated node set per catalog version.
- Avoid shipping Ollama as a dependency. Embedding llama-server directly gives control of builds, ports and router behavior, and avoids Ollama's version-dependent Vulkan defaults.
- Treat ONNX Runtime DirectML as the "any Windows GPU" fallback (AMD/Intel without CUDA). Microsoft has been steering toward WinML/ONNX Runtime execution-provider packages, so check DirectML's maintenance status **[unverified]**.

### Gaps
- No primary source fetched for whisper.cpp, sherpa-onnx, stable-diffusion.cpp, CTranslate2, OpenVINO or ONNX Runtime/DirectML release status in Dec 2026.
- The ROCm "10.0" label on llama.cpp Windows assets looks odd and should be re-checked.

---

## 4. Downloads (Hugging Face)

### Takeaway
Use `huggingface_hub` ≥1.x (hf_xet is the default transport) or the `hf` CLI for Python-side downloads, with a single shared cache dir (`HF_HOME`) on the models drive. Pre-check disk space from repo metadata, then run `hf cache verify` and/or compare sha256 against the catalog.

### Cited Findings
- huggingface_hub v1.0 made **hf_xet the default** upload/download backend. `hf_transfer` was removed (`HF_HUB_ENABLE_HF_TRANSFER` is a no-op) and `HF_XET_HIGH_PERFORMANCE` is the tuning knob. Legacy `hf cache scan/delete` were replaced by new `hf cache` subcommands including `hf cache verify` — [HF hub v1 blog](https://huggingface.co/blog/huggingface-hub-v1); [CLI guide](https://huggingface.co/docs/huggingface_hub/en/guides/cli); [cache guide](https://huggingface.co/docs/huggingface_hub/main/en/guides/manage-cache).
- The Xet chunk cache defaults to `~/.cache/huggingface/xet`. A recent release raised the minimum hf-xet to 1.5.2 to fix hangs on poor networks — [cache guide](https://huggingface.co/docs/huggingface_hub/main/en/guides/manage-cache); [releases](https://github.com/huggingface/huggingface_hub/releases).
- The newest stable seen was huggingface_hub **1.25.1 (2026-07-27)**, with 1.26.0rc1 listed — [CERN PyPI mirror](https://simple-repository.app.cern.ch/project/huggingface_hub); [PyPI 1.26.0rc1](https://pypi.org/project/huggingface-hub/1.26.0rc1/) **[newer versions likely by Dec 2026]**.

### Inferences
- Run downloads in a small dedicated "tools" uv env (huggingface_hub + hf_xet), or call the HF HTTP API from the Rust/TS backend. The Python lib is the better choice because Xet chunk dedup and resume are handled for you.
- Use `HfApi.model_info(repo, files_metadata=True)` to get per-file sizes (and LFS sha256) for disk checks (`free > needed × 1.1`) and integrity checks. Pin `revision=<commit sha>` in the catalog so updates are explicit.
- Keep one shared cache and symlink or point each runtime at it. On Windows, symlinks need Developer Mode or admin, and huggingface_hub falls back to copies without symlink support, so `local_dir` downloads per model may be simpler **[background knowledge]**.
- For gated models (Llama, FLUX-dev), the app needs an HF token flow. Store it in the OS keychain (Windows Credential Manager).

### Gaps
- No primary source fetched on Windows symlink behavior in hub 1.x or on resumable downloads in hf_xet.

---

## 5. App shell and backend

### Takeaway
Recommended: **Tauri 2 (Rust core) + React or Svelte frontend + a Python "orchestrator" sidecar** (FastAPI, run from a uv-managed env rather than a PyInstaller freeze). Rust owns process supervision of llama-server/ComfyUI/model workers. Electron is the proven alternative (ComfyUI Desktop, LM Studio, Pinokio) if the team is JS-only.

### Cited Findings
- Tauri 2 sidecars: declare `bundle.externalBin`, with binaries suffixed by target triple (e.g. `my-sidecar-x86_64-pc-windows-msvc.exe`). This requires `tauri-plugin-shell` and a capability with `shell:allow-execute` (`sidecar: true`), plus `shell:allow-kill` from JS. Spawn via `app.shell().sidecar("name").args([...]).spawn()`, which returns an event receiver and a `CommandChild`. The official docs give PyInstaller-built Python servers as a typical sidecar — [Tauri v2 sidecar docs](https://v2.tauri.app/develop/sidecar); [tauri-sidecar guide](https://stuffbucket.github.io/skills/catalog/tauri-sidecar/).
- Known pitfalls: an NSIS reinstall did not replace an externalBin sidecar, and a PyInstaller sidecar was about 71 MB — [tauri #15134](https://github.com/tauri-apps/tauri/issues/15134); [dev.to sidecar lessons](https://dev.to/chenxxpro/bundling-a-cli-binary-as-a-tauri-v2-sidecar-lessons-from-building-a-desktop-app-5po).
- ComfyUI Desktop uses Electron plus uv-installed Python, with native modules needing `electron-rebuild` — [Comfy-Org/desktop](https://github.com/Comfy-Org/desktop).

### Inferences
- Don't freeze the orchestrator with PyInstaller. Ship it as source plus a uv lock, run with the managed Python. This avoids AV false positives and the NSIS replace bug, and allows hot updates.
- Process manager design: a Rust supervisor keeps a table of {runtime, model, pid, port, VRAM reservation, last_used}. Pick free ports on 127.0.0.1, health-check with `/health` polling before routing, and assign a Windows **Job Object** so children die with the app (kill-on-close).
- GPU memory scheduler: before each pipeline step, compute the step's VRAM need (catalog estimate), then evict LRU idle models (llama-server router unload, ComfyUI `/free`, or kill the Python worker) until free VRAM fits. Read real free VRAM from NVML/DXGI, not just bookkeeping. Steps run serially on one GPU by default.
- Electron trade-off: a much larger installer, but a single JS stack and mature auto-update. Flutter and PySide are weaker fits for a web-style node editor (React Flow / Svelte Flow).

### Gaps
- No current (Dec 2026) Tauri vs Electron size/perf numbers were fetched, and Tauri's latest 2.x minor was not checked.

---

## 6. Pipeline / workflow engine and LLM planner

### Takeaway
Build a small typed-DAG engine of your own, with a JSON format modeled on ComfyUI's API-format graph (node id → {type, inputs with literal values or `[node_id, output_index]` links}) plus explicit typed ports. Execute topologically with the VRAM scheduler above. A local LLM planner (llama-server with tool calling + JSON-schema grammar) emits this JSON, which is validated before running.

### Cited Findings
- No sources were fetched specifically for ComfyUI graph format, n8n, LangGraph, Prefect, Flowise or Langflow in this session (budget). See Gaps.
- Related: MCP 2026-07-28 allows any JSON Schema 2020-12 keywords in `inputSchema`/`outputSchema` and any JSON value in `structuredContent` — [MCP changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog). Using JSON Schema 2020-12 for node port and parameter schemas lets the same schemas be reused as MCP tool schemas.

### Inferences (background knowledge, **[unverified]**)
- Port types: `text`, `image`, `audio`, `video`, `mesh3d`, `file`, `json`, plus a `list<T>` modifier. Values are passed by reference (file path / artifact id in an outputs store), not bytes. Add cheap converter nodes automatically (e.g., audio resample, image resize).
- Workflow JSON shape: `{schema_version, nodes:[{id, model_id|tool_id, params, inputs:{port: {from: "n1.out"}}}], outputs:[...]}`. Validate with JSON Schema, then check port-type compatibility and the hardware verdict for each node.
- Borrow ideas: ComfyUI for caching unchanged node outputs and its execution queue/progress over websocket; LangGraph for checkpointed state if loops or human-in-the-loop are needed; n8n/Flowise for UX of node palettes. Pulling in Prefect/LangGraph as a runtime dependency is likely overkill for a local single-GPU executor.
- Planner: give the LLM the catalog of *installed* tools as function schemas and ask it to emit the workflow JSON under a GBNF/JSON-schema constraint (llama-server supports `response_format`/`json_schema` and tool calls). Then dry-run validate and show the graph for user confirmation. Use a mid-size instruct model (7–14B) on Balanced+ and a template library fallback on Eco.

### Gaps
- No sources fetched on ComfyUI API format, LangGraph or n8n internals, or on llama-server's tool-calling and JSON-schema support status. These are needed before finalizing.

---

## 7. MCP server

### Takeaway
Target **MCP spec 2026-07-28** (latest stable), which is stateless with no initialize handshake or sessions. Long-running jobs use the **`io.modelcontextprotocol/tasks` extension**. Implement with the official **Python SDK `mcp` 2.x (`MCPServer`, formerly FastMCP)**, which still serves 2025-era clients from the same endpoint. Offer **stdio** for local desktop clients and **Streamable HTTP on 127.0.0.1** with a bearer token for other local agents.

### Cited Findings
- The 2026-07-28 changes:
  - Protocol-level sessions and the `Mcp-Session-Id` header are removed, as is the `initialize`/`initialized` handshake. Each request carries `_meta` with `io.modelcontextprotocol/protocolVersion` and `clientCapabilities`.
  - New required `server/discover` RPC.
  - `subscriptions/listen` replaces the GET SSE endpoint and `resources/subscribe`.
  - `notifications/progress` still flows on the response stream of the originating request.
  - SSE resumability (`Last-Event-ID`) is removed.
  - The Multi Round-Trip Request pattern (`resultType: "input_required"`) replaces server-initiated elicitation/sampling/roots requests.
  - List results carry `ttlMs`/`cacheScope`.
  - Streamable HTTP POSTs need `Mcp-Method`/`Mcp-Name` headers.
  - Roots, Sampling and Logging are deprecated, and HTTP+SSE transport is Deprecated.
  - Source: [MCP 2026-07-28 changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog).
- Tasks moved from experimental core (2025-11-25) to the official extension `io.modelcontextprotocol/tasks`. A server can answer `tools/call` with a task handle, and the client polls `tasks/get`, sends input via `tasks/update`, and cancels via `tasks/cancel`. `tasks/result` and `tasks/list` are removed — [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog); [SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension.md). One source calls Tasks a beta extension planned to return to core — [MCP blog 2026-07-28](https://blog.modelcontextprotocol.io/posts/2026-07-28/).
- Next spec revisions are targeted for 2027-03-30 and 2027-09-28 — [MCP blog](https://blog.modelcontextprotocol.io/posts/2026-07-28/) (via search summary).
- Python SDK v2: `pip install mcp` → 2.x (2.0.0 stable, 2.0.1 seen). FastMCP was renamed **`MCPServer`** with a new import path. `streamable_http_app()` serves both 2025-era (initialize) and 2026 clients with no flag. HTTP client types moved to httpx2. The separate PrefectHQ `fastmcp` project is a different codebase — [PyPI mcp 2.0.1](https://pypi.org/project/mcp/2.0.1/); [What's new in v2](https://py.sdk.modelcontextprotocol.io/whats-new/); [migration guide](https://py.sdk.modelcontextprotocol.io/migration/); [newreleases mcp 2.0.0](https://newreleases.io/project/pypi/mcp/release/2.0.0).

### Inferences
- Tool design: one tool per installed model capability (e.g., `generate_image__flux_schnell`) plus generic `run_pipeline(workflow_id, inputs)`, `list_models`, `install_model` (gated by a user confirmation in the app UI), and `plan_pipeline(task)`. Return tools deterministically sorted (spec SHOULD), and send `toolsListChanged` via `subscriptions/listen` when installs change.
- Outputs: expose as resources (`aistore://outputs/<job>/<file>`) and return `resource_link` content plus small inline previews. For tasks over ~2 s (image/video gen), return a task handle and stream progress.
- Security: bind only to 127.0.0.1. Require a random bearer token stored in the app config. Validate `Origin`/`Host` to block DNS rebinding from browsers. Keep stdio as the default for Claude Desktop-style clients. Gate destructive or expensive tools (install, delete) behind in-app approval.
- The TypeScript SDK is the alternative if the backend is Node/Electron. Its 2026-07-28 support status was not checked.

### Gaps
- The Tasks extension status (beta vs stable) and client support (which desktop clients poll tasks) were not confirmed. TypeScript SDK version not fetched.

---

## 8. Catalog format, hosting and signing

### Takeaway
Use a GitHub-hosted repo of per-model manifest files (JSON or YAML validated by a published JSON Schema), compiled by CI into a single signed `catalog.json` index served statically (GitHub Pages/Releases or a CDN). The app verifies the signature, then pins HF repo revisions and file sha256s.

### Cited Findings
- Pinokio's model of per-app scripts (`install.js`, `start.js` with `shell.run`, `venv`, `path` steps) is a precedent for "launch recipe" manifests — [example install.js](https://huggingface.co/tonyshark/FLUX.1-dev/blob/main/install.js); [pinokio repo](https://github.com/pinokiocomputer/pinokio).
- LM Studio versions its runtime engines separately from the app (extension packs), which suggests versioning runtime recipes separately from model entries — [LM Studio changelog](https://lmstudio.ai/changelog).

### Inferences (proposed schema, **[design proposal]**)
```json
{
  "id": "flux1-schnell-q8", "schema_version": 1, "name": "FLUX.1 schnell (Q8 GGUF)",
  "category": "image-generation", "license": {"spdx": "apache-2.0", "gated": false, "url": "..."},
  "source": {"hf_repo": "org/repo", "revision": "<commit-sha>",
             "files": [{"path": "x.gguf", "size": 12345, "sha256": "..."}]},
  "runtime": {"kind": "comfyui|llama-server|sdcpp|python", "recipe": "diffusers-cu130@3"},
  "env_recipe": {"python": "3.12", "torch": ">=2.13", "requirements_lock": "recipes/diffusers-cu130.lock",
                 "extra_wheels": ["sageattention"], "platforms": ["win-x64-cuda","linux-x64-cuda","mac-arm64"]},
  "launch": {"cmd": ["{env}/python", "-m", "aistore_worker", "--model", "{model_dir}"], "health": "/health"},
  "io": {"inputs": [{"name": "prompt", "type": "text"}], "outputs": [{"name": "image", "type": "image"}]},
  "ui": "image-gen-form",
  "requirements": {"tiers": {"eco": "cannot", "balanced": "slow", "high": "ok", "max": "ok"},
                   "vram_gb": {"min": 8, "recommended": 16}, "ram_gb": 16, "disk_gb": 13},
  "safety": {"format": "safetensors|gguf", "trust_remote_code": false}
}
```
- Hosting: the GitHub repo is the source of truth. CI validates the schema, fetches HF metadata to fill sizes and hashes, builds `catalog-v1.json` and signs it (minisign/Ed25519, or Sigstore cosign keyless with GitHub OIDC). The app embeds the public key, fetches with ETag, and refuses unsigned or downgraded catalogs (monotonic `catalog_version`).
- Separate "recipes" (env locks per runtime/backend) from "models" so one torch bump updates many models.

### Gaps
- No sources fetched on Sigstore/minisign for desktop catalog signing or on TUF. Consider TUF (e.g., `python-tuf` / `tough` in Rust) if rollback and freeze protection matter.

---

## 9. Security

### Takeaway
Prefer safetensors and GGUF only. Refuse pickle (`.bin/.pt/.ckpt`) unless the catalog marks it as reviewed. Never enable `trust_remote_code` except for catalog-reviewed models pinned to a commit. Verify sha256 of every file. Run model workers as separate processes with least privilege. Full sandboxing on Windows is hard, so the curated catalog is the main control.

### Cited Findings
- Pickle remains a live threat. Kaspersky (via SC World/TechRadar) reports more than 7,500 malicious pickle detections Jan–Nov 2026, peaking in August. JFrog (2024) found about 95% of malicious models it identified used PyTorch pickle format — [SC World](https://www.scworld.com/brief/security-researchers-identify-malicious-ai-models-on-hugging-face) (secondhand figures).
- PickleScan had three zero-day bypass CVEs in Dec 2025 (e.g., CVE-2025-10155). safetensors has passed an independent audit with no critical ACE findings — [CSA research note (May 2026)](https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/05/CSA_research_note_malicious-ai-model-repositories-attack-surface_20260510-csa-styled.pdf).
- Hugging Face advises loading only from trusted users and orgs, relying on signed commits, and reviewing the import list shown for pickled files — [HF pickle scanning docs](https://huggingface.co/docs/hub/security-pickle).
- Trail of Bits' Fickling can enforce an allowlist of safe imports when loading pickles — [Trail of Bits blog](https://blog.trailofbits.com/2025/09/16/ficklings-new-ai/ml-pickle-file-scanner/).
- ML-based pickle detection research (SafePickle) reports 90.01% F1 vs 7–63% for existing scanners (authors' claim) — [arXiv 2602.19818](https://arxiv.org/abs/2602.19818).
- `torch.load` now reads safetensors natively (PyTorch 2.13) — [PyTorch 2.13 blog](https://pytorch.org/blog/pytorch-2-13-release/).

### Inferences
- `trust_remote_code=True` executes arbitrary repo Python. Mitigate by pinning `revision` to a reviewed commit, vendoring the code into the recipe, and setting `HF_HUB_OFFLINE=1` at runtime so code can't change after review **[background knowledge; no source fetched]**.
- Process isolation on Windows: run workers under a Job Object with memory limits. Consider AppContainer or a restricted token, and block network egress via Windows Firewall rules per worker exe to enforce "offline". True sandboxing of CUDA workloads (Windows Sandbox / WSL2 / Hyper-V) costs GPU access or setup complexity.
- Code from custom ComfyUI nodes is the largest third-party code surface. Allow only a curated, pinned node set.

### Gaps
- No primary source on `trust_remote_code` risks, Windows AppContainer use with GPU workloads, or HF's current malware/secret scanning status for safetensors.

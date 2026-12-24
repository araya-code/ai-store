# AI Store

A free, offline "app store" for open-source AI models. It detects your PC, recommends the right
version of each model (Eco / Balanced / High / Max), downloads it straight from Hugging Face,
sets up everything it needs, and gives it a simple screen. Models can be chained into
pipelines, and any MCP-capable AI (Claude, Gemini CLI, Cursor, VS Code) can use them too.

> AI Store only links to models on Hugging Face. Many models are **non-commercial**; every model
> page shows its license and AI Store asks you to accept it before installing. Provided as is,
> with no liability for how models or their outputs are used.

## Install (end users)

New to AI? Read the [user guide](docs/USER_GUIDE.md).

**[Download the latest installer](https://github.com/araya-code/ai-store/releases/latest)** (`AI-Store_<version>_x64-setup.exe`, about 31 MB) and run it.
Windows SmartScreen may warn because the app is not code-signed yet: click *More info → Run anyway*.
To build it yourself, run `scripts/package.ps1`. On first
launch the app installs its own Python engine into `%LOCALAPPDATA%\AIStore\engine-venv` (about
15 seconds plus download time), then opens. Nothing else to install. If setup is interrupted, the
next launch repairs it. Behind a company proxy, set `HTTPS_PROXY`.

## Help test it (NVIDIA, Intel, no GPU)

AI Store has only been tested on one AMD PC so far. If you have an NVIDIA card, an Intel GPU or a PC
without a GPU, please pick an open [testing ticket](https://github.com/araya-code/ai-store/issues?q=is%3Aopen+label%3Aneeds-testing)
and follow the steps in the [testing guide](docs/TESTING.md). It takes 10–30 minutes.

## Change or extend it

The [developer guide](docs/DEVELOPER_GUIDE.md) explains how the app is built and how to add a model,
a task, a feature or a pipeline, and how to publish a new version.

## Run it (developers)

Requirements: Windows 11, [uv](https://docs.astral.sh/uv/), Node 20+, and Rust (only for the desktop window).

```powershell
# 1. Engine (Python, managed by uv): API, model runtimes, MCP. Serves the UI on http://127.0.0.1:47860
cd engine
uv run aistore-engine serve

# 2. UI (only needed after changing it; the engine serves app/dist)
cd app
npm install
npm run build          # or `npm run dev` for hot reload on http://localhost:5173

# 3. Desktop window (Tauri). Starts the engine by itself if it is not running.
cd app
npx tauri dev          # or `npx tauri build` for an installer
```

Command line:

```powershell
uv run aistore-engine hardware                 # what llmfit detected, and your tier
uv run aistore-engine catalog                  # every model with a fit verdict for this PC
uv run aistore-engine install kokoro-82m --yes # install without the UI
uv run aistore-engine mcp                      # MCP server over stdio
```

## Use it from Claude, Gemini CLI, Cursor (MCP)

Settings → "Use AI Store from other AI apps (MCP)" shows the exact config for your install. For a developer
checkout it is:

```json
{ "mcpServers": { "ai-store": { "command": "C:\\path\\to\\ai_store\\engine\\.venv\\Scripts\\python.exe",
  "args": ["-m", "aistore_engine", "mcp"] } } }
```

Tools: `get_hardware`, `search_models`, `model_details`, `install_model`, `setup_for_task`, `chat`,
`generate_image`, `generate_video`, `transcribe`, `speak`, `list_pipelines`, `run_pipeline`,
`plan_pipeline`, `export_to_app`, `recent_outputs`, `dub_media`, `clone_voice`, `remove_background`, `depth_map`, `upscale_image`, `edit_image`.

## How it is built: existing open-source parts plus a thin layer of our own

| Job | Open-source part we reuse | License |
|---|---|---|
| Detect GPU, VRAM and backend | [llmfit](https://github.com/AlexsJones/llmfit) | MIT |
| Chat, code, vision, translation models | [llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server` (its built-in web chat UI is embedded) | MIT |
| Images and video | [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) | MIT |
| Music | [audio.cpp](https://github.com/0xShug0/audio.cpp) | Apache-2.0 |
| Speech to text / text to speech | [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Apache-2.0 / MIT |
| Python environments | [uv](https://github.com/astral-sh/uv) | Apache-2.0 / MIT |
| Downloads from Hugging Face | [huggingface_hub](https://github.com/huggingface/huggingface_hub) | Apache-2.0 |
| MCP server | [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | MIT |
| Desktop window / UI | [Tauri 2](https://tauri.app), React, Tailwind, lucide icons | MIT / Apache-2.0 |

Our own code is the glue: the catalog, tier rules, installer, job and progress system, pipeline
engine and planner, MCP tools, export to Unity/Godot, and the store UI.

```
ai_store/
  catalog/            one JSON manifest per model + pipelines; tools/build.py checks every repo/file on HF
  engine/             Python: FastAPI on 127.0.0.1:47860, runtimes, installer, pipelines, MCP
    src/aistore_engine/recipes/speech_worker.py   runs inside the isolated "speech" uv environment
  app/                React UI (served by the engine) + src-tauri (desktop window)
  reports/            research report and full plan
```

Data lives in `%LOCALAPPDATA%\AIStore` (`models`, `runtimes`, `envs`, `outputs`, `state`).

## Add a model

1. Add `catalog/models/<id>.json` (copy a similar one). For each version give its `tier`, `vram_gb`,
   `ram_gb` and `files` (Hugging Face `repo` + `path` or `include` patterns + the CLI `arg`).
2. Run `uv run --project engine python catalog/tools/build.py`. It fails if any repo or file is
   missing, fills real sizes and gated status, and writes `catalog/dist/catalog.json`.
3. No engine code is needed if the model uses an existing runtime (`llamacpp`, `sdcpp`, `speech`).

Models whose runtime is not built yet (voice cloning, 3D, lip-sync) are in the catalog with
`"available": false` and show as "Coming soon".

## Status

Working now (tested on an AMD RX 9060 XT 16 GB with Vulkan):

- Home screen asks "What do you want to do?" with task buttons: Chat & write, Make images,
  Make videos, Text to voice, Voice to text, Dub a video, Clone a voice, Remove backgrounds,
  Write code, Translate, Read images & documents. A task can need several models (dubbing =
  speech-to-text + translation + voice); they are installed together. A short Welcome flow on
  first launch shows the detected PC and offers a starter set.
  One click: AI Store picks the best model for your PC, shows one permission box (download size
  and licenses), installs everything and opens a ready screen. You can still pick models
  yourself in the Store.
- Store with hardware tiers, fit verdicts, license badges, filters, model pages, local reviews.
- Installing with one permission step: runtime and weights downloaded and set up automatically.
- Chat through llama.cpp's UI, Image Studio, Video Studio, Voice Studio (transcribe with .srt,
  54-voice TTS, microphone input).
- Video Studio makes short clips from text or from a start image with Wan 2.2 TI2V 5B through
  stable-diffusion.cpp (NVIDIA via CUDA, AMD/Intel via Vulkan). Output is `.webm`.
- Voice: Kokoro speaks 9 languages (English US/UK, Spanish, French, Hindi, Italian, Japanese,
  Portuguese, Chinese). The speech environment pins sherpa-onnx 1.13.8 because 2.x dropped
  multi-language Kokoro.
- Dubbing (Voice Studio → Translate & dub): any video or recording → transcribe → translate with a
  local model → Kokoro speaks each line in time → new .mp4 (or .wav) plus translated .srt.
  Videos that cannot be copied into MP4 (e.g. VP8 .webm) are re-encoded to H.264.
- Voice cloning (Voice Studio → Voice cloning): Kyutai Pocket TTS through sherpa-onnx, English,
  5–15 s reference clip, behind a consent checkbox; outputs are tagged AI-generated in metadata.
- Image Tools: background removal (BiRefNet lite, MIT), depth maps with a 16-bit PNG for game
  engines (Depth Anything V2 small, Apache-2.0) and 4x upscaling (Real-ESRGAN general x4v3,
  BSD-3). All run on the CPU in seconds.
- Music Studio: instrumental music from a short description with Stable Audio 3 Small through
  [audio.cpp](https://github.com/0xShug0/audio.cpp) (30 s of music in about 6 s on a 16 GB card).
- Image Studio → "Edit a photo": change a picture with an instruction (Qwen-Image-Edit 2511
  through stable-diffusion.cpp, 18.6 GB download, High tier; about 6 minutes per edit on a 16 GB card).
- Read images & documents: PaddleOCR-VL 1.8 in Chat (attach a photo); reads receipts and scans.
- More image models verified on GPU: SDXS-512 and DreamShaper 8 LCM (about 5 s per picture).
- Pipelines: 18 ready-made workflows (product photo studio, photo makeover, game asset pack,
  podcast intro, product ad, blog post with cover, lecture to quiz, social post pack,
  translate & speak, plus the video ones). Steps can now also remove backgrounds, make depth
  maps, upscale, edit photos and clone a voice (voice cloning asks for consent on every run), including 3 video ones (Idea to video clip, Picture then
  animate it, Animated story scene with narration), plus a "describe a task" planner. The step
  editor lets you customise any pipeline: change step type, model or text, wire outputs, add,
  remove or reorder steps, and save your own as "My pipelines". The "Set up" button installs any
  missing models in one click.
- Model pages show demos we generated ourselves with each model (images, voice samples, example
  answers). Regenerate them with the engine running:
  `uv run --project engine python catalog/tools/make_demos.py --all-installed`, then run `build.py`.
- MCP server, and export of results into Unity, Godot or Blender projects.
- Updates: AI Store tells you when a new version is on GitHub, and Settings → Updates can download
  the newest model list without reinstalling the app (models the app cannot run yet show
  "Needs a newer AI Store").
- One-click problem reports: a failed job has a "Report this problem" button that opens a GitHub
  issue already filled in with your GPU, app version and the error. Model reviews can be shared on
  GitHub from the model page.
- Safety nets: leftover model servers from a crash are stopped when the engine starts, and big
  image models check free memory before they start instead of crashing.
- Every push is checked on GitHub (catalog, engine tests, UI build), and pushing a version tag
  builds and publishes the installer automatically (see the developer guide).

GPUs: one app for all PCs. NVIDIA cards get CUDA builds automatically (llama.cpp CUDA 13 needs
driver 580+ and an RTX 20-series or newer; older cards or drivers fall back to Vulkan
automatically). AMD and Intel use Vulkan. With no GPU, AI Store uses CPU builds.

Next, per the plan in `reports/`:

- A PyTorch / ComfyUI runtime for music (ACE-Step), heavier video, lip-sync and 3D.
- Multilingual voice cloning and an audible/inaudible watermark.
- Show shared GitHub reviews inside the app.
- Signed model lists, one-click app updates and a code-signed installer.
- Testing on real NVIDIA hardware (the CUDA path is implemented but not yet run on an NVIDIA card).

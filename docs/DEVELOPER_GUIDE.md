# Developer guide: how AI Store works and how to change it

This guide is for anyone who wants to fix a bug, add a model, add a feature or publish a new version.
You do not need to understand the whole app first. Find the task you want in the table of contents,
and follow the steps.

- [1. The big picture](#1-the-big-picture)
- [2. Set up your computer](#2-set-up-your-computer)
- [3. Where everything is](#3-where-everything-is)
- [4. Common changes, step by step](#4-common-changes-step-by-step)
- [5. NVIDIA, AMD, Intel: how the GPU backend is chosen](#5-nvidia-amd-intel-how-the-gpu-backend-is-chosen)
- [6. Check your change](#6-check-your-change)
- [7. Publish a new version](#7-publish-a-new-version)
- [8. Rules we follow](#8-rules-we-follow)

## 1. The big picture

AI Store has three layers:

```
 Desktop window (Tauri, Rust)       app/src-tauri/      sets up the engine on first run, then opens the UI
        │
 UI (React + TypeScript)             app/src/            the screens: store, studios, pipelines, settings
        │  HTTP calls to http://127.0.0.1:47860/api/...
 Engine (Python, FastAPI)            engine/             hardware check, downloads, runs models, pipelines, MCP
        │  starts these programs:
 Runtimes (open-source, downloaded)  %LOCALAPPDATA%\AIStore\runtimes\   llama.cpp, stable-diffusion.cpp
 Recipe environments (uv venvs)      %LOCALAPPDATA%\AIStore\envs\       "speech": sherpa-onnx, faster-whisper, onnxruntime
```

The **catalog** (`catalog/`) is plain JSON: one file per model, one file per pipeline. Most new
models need **no code at all**, only a JSON file.

What happens when a user clicks a task such as "Make images" on Home:

1. `setup.py` picks the best installed or installable model for that task and this PC
   (it ranks by fit for the hardware tier, then quality, then smaller size).
2. The UI shows one permission box (download size and licenses).
3. `installer.py` downloads the runtime (`runtimes.py`) and the model files from Hugging Face.
4. The UI opens the screen for that task, which calls the engine API (for example `POST /api/image`).
5. The engine runs the model through `backends.py`, as a background **job** with progress (`jobs.py`).

## 2. Set up your computer

You need Windows 10/11, [uv](https://docs.astral.sh/uv/), Node.js 20+, and Rust (only to build the
desktop window or the installer).

```powershell
git clone https://github.com/araya-code/ai-store
cd ai-store

# Engine: http://127.0.0.1:47860 (it also serves the built UI)
cd engine
uv run aistore-engine serve

# UI, in a second terminal
cd app
npm install
npm run dev        # hot reload on http://localhost:5173, talks to the engine above
```

The development engine and the installed app share the same data folder,
`%LOCALAPPDATA%\AIStore` (models, runtimes, outputs). Close the installed app before running the
engine yourself, because both use port 47860.

**Do not keep the code in a OneDrive, Dropbox or Google Drive folder.** Builds write thousands of
files, and the sync program then uses a lot of memory (we saw OneDrive use 10 GB of RAM, which made
big models crash) and breaks uv's file links (`os error 396`). Use a plain folder such as
`C:\dev\ai-store`. If you must, set `UV_LINK_MODE=copy`.

Tests (no GPU or internet needed): `uv run --project engine --group dev pytest engine/tests -q`.
If the engine is running from `engine/.venv`, Windows locks that folder; run the tests in a second
environment by setting `UV_PROJECT_ENVIRONMENT` to another folder first.

## 3. Where everything is

### Engine (`engine/src/aistore_engine/`)

| File | What it does |
|---|---|
| `api.py` | All HTTP endpoints. Loads the feature modules listed in `FEATURES` automatically |
| `hardware.py` | Detects GPU, VRAM, RAM, NVIDIA driver, and picks the backend (`cuda`, `vulkan`, `cpu`) and tier |
| `catalog.py` | Loads `catalog/dist/catalog.json` and gives each model a fit verdict for this PC |
| `setup.py` | The Home tasks (`TASKS`), and "pick the best model for this task" |
| `installer.py` | Downloads model files from Hugging Face, with resume and a disk-space check |
| `runtimes.py` | Downloads llama.cpp / stable-diffusion.cpp builds (`NATIVE`) and creates uv environments (`RECIPES`) |
| `backends.py` | Runs models: chat servers (`llama-server`), image and video (`sd-cli`), speech (worker scripts) |
| `jobs.py` | Background jobs with progress, logs and cancel |
| `pipelines.py` | Pipeline engine: step types (`STEP_TYPES`), checks, running, the planner |
| `mcp_server.py` | MCP tools for Claude, Gemini and other AI apps |
| `dub.py`, `voiceclone.py`, `imagetools.py`, `imageedit.py` | Feature modules, each with its own `router` |
| `recipes/*_worker.py` | Scripts that run **inside** the speech environment (they can import sherpa-onnx etc.) |
| `paths.py` | Every folder path. Data lives in `%LOCALAPPDATA%\AIStore` |
| `state.py` | `installed.json`, `settings.json`, reviews |

### UI (`app/src/`)

| File | What it does |
|---|---|
| `App.tsx` | Navigation and routes (which page shows for which menu item) |
| `api.ts` | Every call to the engine, with TypeScript types. Add new endpoints here |
| `setup.tsx` | The setup/permission dialog used by Home and the studios |
| `pages/Home.tsx` | Task buttons. Icons for tasks are mapped here |
| `pages/*.tsx` | One file per screen (Store, ModelDetail, ImageStudio, VideoStudio, VoiceStudio, Pipelines, Settings, ...) |
| `Welcome.tsx` | First-run screen |

### Desktop window (`app/src-tauri/`)

| File | What it does |
|---|---|
| `src/bootstrap.rs` | First run: installs uv, then `uv sync` puts the engine in `%LOCALAPPDATA%\AIStore\engine-venv`. Log: `%LOCALAPPDATA%\AIStore\bootstrap.log` |
| `src/main.rs` | Starts the engine, opens the window, allows only one copy of the app |
| `tauri.conf.json` | App name, **version**, and which files go into the installer (`resources`) |

### Catalog (`catalog/`)

| Path | What it is |
|---|---|
| `models/<id>.json` | One model: name, license, task, versions per tier, Hugging Face files, run settings |
| `pipelines/<id>.json` | One ready-made pipeline |
| `media/<id>/` | Demo pictures, audio and video shown on the model page |
| `tools/build.py` | Checks every Hugging Face repo and file, fills in real sizes, writes `dist/catalog.json` |
| `tools/make_demos.py` | Makes demo media with the installed models |

## 4. Common changes, step by step

### Add a model that uses an existing runtime (no code)

Runtimes: `llamacpp` (chat, code, translate, vision), `sdcpp` (images, video, photo edit),
`speech` (speech, voice, image tools).

1. Copy a similar file in `catalog/models/` (for example `dreamshaper-8-lcm.json` for an image model).
2. Change `id`, `name`, `license`, `app`/`category`, and for each version its `tier`, `vram_gb`,
   `ram_gb` and `files` (Hugging Face `repo`, then `path` or `include`, and the command-line `arg`).
3. Run `uv run --project engine python catalog/tools/build.py`. It fails if a repo or file does not
   exist, and it writes `catalog/dist/catalog.json`.
4. In the app: Store → your model → Install → try it.
5. Optional: make demos with `uv run --project engine python catalog/tools/make_demos.py <id>`, then run `build.py` again.

If a non-commercial license applies, set `license` correctly: the app shows the warning by itself.

### Add a task to Home

1. Add an entry to `TASKS` in `engine/src/aistore_engine/setup.py` (`id`, `app`, `title`, `blurb`,
   `icon`, `route`). A task that needs several models lists them in `needs` (see `dub`).
2. Add the icon in `app/src/pages/Home.tsx` (icons come from `lucide-react`).
3. If the task opens a new screen, add the route in `app/src/App.tsx`, and the app name in
   `APP_NAME` in `app/src/setup.tsx`.

### Add a new feature (a new API plus a screen)

Follow `imagetools.py`, which is the simplest example:

1. Create `engine/src/aistore_engine/<feature>.py` with `router = APIRouter()` and your endpoints.
   Long work runs as a job: see `jobs.start(...)` in the existing modules.
2. Add `<feature>` to `FEATURES` in `api.py`.
3. If it needs Python libraries that the engine does not have, put the work in a worker script in
   `recipes/` and run it with `backends._worker(job, args, p0, p1, script_name="<name>_worker.py")`.
   The worker prints `PROGRESS <0..1> <message>` lines and finally one `RESULT <json>` line.
   Add the libraries to `RECIPES["speech"]["packages"]` in `runtimes.py`.
4. Add the calls to `app/src/api.ts`, a page in `app/src/pages/`, and the route in `App.tsx`.
5. Optional: an MCP tool in `mcp_server.py` (copy `remove_background`), and a pipeline step in
   `STEP_TYPES` in `pipelines.py`.

### Add or change a pipeline

Pipelines are JSON in `catalog/pipelines/`. Each step has `id`, `uses` (a step type from
`STEP_TYPES` in `pipelines.py`) and `with` (its inputs). Use `{{inputs.<name>}}` for user inputs and
`{{steps.<id>.<output>}}` for an earlier step's output. `build.py` checks every pipeline.

### Update llama.cpp or stable-diffusion.cpp

Change the file names in `NATIVE` in `runtimes.py` (each backend has its own zip files, and a
pattern that finds the newest release). Test chat and images on your GPU afterwards: new builds
sometimes change command-line flags.

## 5. NVIDIA, AMD, Intel: how the GPU backend is chosen

- `hardware.py` → `_backend_for()` (called from `detect()`): NVIDIA → `cuda`, AMD and Intel → `vulkan`, no GPU → `cpu`.
- `hardware.py` → `nvidia_info()` reads the driver and compute capability from `nvidia-smi`:
  - `cuda13_ok`: driver 580+ and compute capability 7.5+ (RTX 20 series or newer). Needed for llama.cpp's CUDA build.
  - `cuda12_ok`: driver 525+ and compute capability 5.0+. Needed for stable-diffusion.cpp's CUDA build.
- `runtimes.py` → `NATIVE` lists the CUDA and Vulkan zip files. The backend is chosen per runtime:
  an older card can use CUDA for images but Vulkan for chat.
- `backends.py` → `_run_sd()` adds `--offload-to-cpu` when the GPU has less VRAM than the model
  needs. A model can add its own flags in its catalog `run.args` (Qwen-Image-Edit uses
  `--max-vram -2` to keep 2 GB of VRAM free).

When an NVIDIA tester reports a problem, these are the places to look first.

## 6. Check your change

GitHub Actions runs the **Check** workflow on every push to `main` and every pull request.
A red X means a check failed. Click **Details** beside the failed check to see which step failed and why.

Run the same checks from the repo root in PowerShell.

```powershell
uv sync --project engine
uv run --project engine python catalog/tools/build.py
if (Test-Path engine/tests) {
    uv run --project engine --group dev pytest engine/tests -q
}
uv run --project engine python -m compileall -q engine/src

cd app
npm ci
npm run build
npm run lint
cd ..
```

The catalog check needs internet access to reach Hugging Face. Then test the feature in the app on
your own PC, and write in the pull request what GPU you tested on.

## 7. Publish a new version

1. Set the same version in `engine/pyproject.toml`, `app/src-tauri/tauri.conf.json`, and
   `app/src-tauri/Cargo.toml` (for example `0.1.1`). Then update the two lock files so they match:
   ```powershell
   uv lock --project engine
   cd app/src-tauri; cargo update -p ai-store; cd ../..
   ```
   Commit all five files and get them into `main`. (The engine reads its own version from
   `engine/pyproject.toml`, so there is nothing else to change.)
2. Create and push the version tag from the updated `main` commit.
   ```powershell
   git tag v0.1.1
   git push origin v0.1.1
   ```
3. The **Release Windows installer** workflow runs the tests, checks the tag against all three files, builds the
   installer, and publishes it with a SHA-256 checksum on the Releases page. Check the run in the
   **Actions** tab. If you can, install the release on a clean user account or PC and check the first launch.

   A tag with a dash, such as `v0.2.0-rc1`, is published as a **pre-release**: friends can download it
   for testing, but the normal download link and the in-app update check keep offering the last
   stable version.

### Publish by hand if the workflow is unavailable

Check out the tagged commit and run these commands from the repo root.

```powershell
npm --prefix app ci
.\scripts\package.ps1 -VersionTag v0.1.1
$installer = 'AI-Store_0.1.1_x64-setup.exe'
Copy-Item 'app/src-tauri/target/release/bundle/nsis/AI Store_0.1.1_x64-setup.exe' $installer
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $installer).Hash.ToLowerInvariant()
Set-Content -LiteralPath "$installer.sha256" -Value "$hash  $installer" -Encoding ascii
gh release create v0.1.1 $installer "$installer.sha256" --verify-tag --generate-notes
```

If the release already exists, use
`gh release upload v0.1.1 $installer "$installer.sha256" --clobber` to replace the files.

Users then download it from the Releases page. Installing over the old version keeps their models.

## 8. Rules we follow

- **Reuse open-source parts** instead of writing them ourselves (see the table in the README).
- **Only models that install and work.** Test a model on a real PC before marking it available.
  Untested models stay `"available": false` ("Coming soon").
- **Licenses are shown, never hidden.** Non-commercial models must keep their warning.
- **Voice cloning always asks for consent.** Do not remove the consent check in
  `voiceclone.py`, `pipelines.py` or the UI.
- **One change per pull request**, with a short description of what you tested and on which GPU.
- Never commit tokens, passwords or `.env` files.

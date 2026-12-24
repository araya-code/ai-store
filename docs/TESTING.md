# Testing AI Store (for friends with NVIDIA, Intel or other PCs)

Thank you for testing! AI Store was built and tested on **one AMD PC** (Radeon RX 9060 XT 16 GB,
Vulkan). Everything below was **never run on an NVIDIA card**. Your test tells us whether it works.

Each test has a **GitHub issue** (a "ticket") with the label `needs-testing`:
<https://github.com/araya-code/ai-store/issues?q=is%3Aopen+label%3Aneeds-testing>.
Pick one, do the steps, and post your result as a comment on that issue. It takes 10–30 minutes
per test, mostly download time.

## Before you start

1. Download and install the latest `AI-Store_..._x64-setup.exe` from
   [Releases](https://github.com/araya-code/ai-store/releases/latest). If Windows says
   "Windows protected your PC", click **More info → Run anyway** (the app is not code-signed yet).
2. Open AI Store. The first launch sets up the engine (1–2 minutes, needs internet).
3. Update your NVIDIA driver if it is older than **580** (check with `nvidia-smi` in a terminal).
   Older drivers should still work through a fallback; that fallback is test **T2**.

## Information to include in every report

Open these two links in your browser while AI Store is running, and paste what they show:

- <http://127.0.0.1:47860/api/hardware>: your GPU, VRAM, driver, the backend AI Store chose
  (`cuda`, `vulkan` or `cpu`) and your tier
- <http://127.0.0.1:47860/api/runtimes>: which runtime builds were downloaded (`cuda` or `vulkan`)

If something fails, also paste:

- the red error message in the app (copy its text)
- <http://127.0.0.1:47860/api/jobs>: recent jobs and their errors
- the files in `%LOCALAPPDATA%\AIStore\state\` whose names start with `llama-`, and
  `%LOCALAPPDATA%\AIStore\bootstrap.log` if the first launch failed

Report template (copy this into your comment):

```
GPU / VRAM / driver:
Backend shown in /api/hardware:
Tier:
Result: PASS / FAIL / PARTIAL
Time taken (for generation tests):
What I saw / error text:
```

## The tests

| ID | What to test | Who can test it |
|---|---|---|
| T1 | Chat on NVIDIA (llama.cpp CUDA build) | NVIDIA RTX 20-series or newer, driver 580+ |
| T2 | Fallback for older NVIDIA cards or drivers | GTX 10-series, or driver older than 580 |
| T3 | Make images on NVIDIA (stable-diffusion.cpp CUDA build) | any NVIDIA, 6 GB+ VRAM |
| T4 | Make videos on NVIDIA | NVIDIA 12 GB+ VRAM |
| T5 | Edit a photo with Qwen-Image-Edit | 12 GB+ VRAM, 24 GB+ RAM, 20 GB free disk |
| T6 | Translate with Hy-MT3 | anyone |
| T7 | Pipelines "Game asset pack" and "Photo makeover" | 8 GB+ VRAM |
| T8 | Intel Arc or integrated GPU (Vulkan), and PCs with no GPU (CPU) | Intel GPU or no GPU |
| T9 | MCP: use AI Store from Claude Desktop or another AI app | anyone |
| T10 | Make music on NVIDIA and Intel (audio.cpp Vulkan build) | any GPU with 4 GB+ VRAM |

### T1: Chat on NVIDIA
1. Home → **Chat & write** → **Set up**. Accept the permission box.
2. Wait for "Ready", type "Write a haiku about rain".
3. **Pass** if the answer appears within a few seconds and `/api/runtimes` shows `llamacpp` with
   `cuda`. Note how many words per second it feels like (or tokens/s if shown).

### T2: Older NVIDIA card or driver
1. Same steps as T1 on a GTX 10-series card, or with a driver below 580.
2. **Pass** if chat still works. `/api/runtimes` should show `vulkan` for `llamacpp`, because the
   CUDA 13 build needs an RTX 20-series or newer and driver 580+.

### T3: Images on NVIDIA
1. Home → **Make images** → **Set up**.
2. Prompt: `a red fox in fresh snow, golden hour, photo`. Click **Generate**.
3. **Pass** if a picture appears. Write down the time. On our AMD card, SDXS-512 took about 5 seconds.

### T4: Video on NVIDIA
1. Home → **Make videos** → **Set up** (Wan 2.2 TI2V 5B, about 8 GB download).
2. Prompt: `a fox walking through snow`. Click **Make video**.
3. **Pass** if a `.webm` clip plays. Write down the time. On our AMD card it took about 2 minutes.

### T5: Edit a photo
1. Home → **Edit photos** → **Set up** (about 18.6 GB download).
2. Choose any photo, type the instruction `make it a snowy winter scene` and click **Edit**.
3. **Pass** if the edited picture keeps the subject and adds snow. Write down the time and your VRAM.
   On our AMD RX 9060 XT 16 GB it took about 6 minutes.
   If you see `ErrorOutOfDeviceMemory` or `out of memory`, paste the full error.
   This model also needs about 20 GB of **free** memory (RAM + page file) while it runs, because parts
   of it are kept in normal memory. Close browsers and other big programs first. If AI Store says
   there is not enough free memory, write down how much it says is free.

### T6: Translate
1. Home → **Translate** → **Set up**.
2. Translate a short English paragraph into Hindi, Spanish or your language.
3. **Pass** if the translation is correct and is not just the English text repeated.

### T7: Pipelines
1. Left menu → **Pipelines** → **Game asset pack for Unity** → **Set up**, then **Run pipeline**.
2. Do the same for **Photo makeover**, using any photo.
3. **Pass** if every step finishes and the results open. If a step fails, write down which one.

### T8: Intel GPU, or no GPU
1. Do T1 and T3.
2. `/api/hardware` should show `vulkan` for Intel and `cpu` for a PC with no GPU. CPU will be
   slow; that is expected. We only need to know that it works.

### T9: MCP
1. **Settings** → "Use AI Store from other AI apps (MCP)" → copy the config into Claude Desktop
   (or Cursor, or Gemini CLI) and restart that app.
2. Ask it: "Use AI Store to tell me my hardware tier, then generate an image of a cat."
3. **Pass** if it calls `get_hardware` and `generate_image` and the image appears in AI Store's outputs.

### T10: Make music on NVIDIA and Intel
1. Home → **Make music** (or sidebar → **Music Studio**) → **Set up** (Stable Audio 3 Small, about 1.7 GB, plus the music engine).
2. Describe: `uplifting lo-fi hip hop beat with warm piano chords`. Length 30 seconds. Click **Generate**.
3. **Pass** if you hear real music (not silence or hiss). Write down the time. On our AMD card it took
   about 6 seconds. `/api/runtimes` should show `audiocpp` with `vulkan` (music uses Vulkan on every
   GPU for now, because audio.cpp's CUDA build may crash on CPUs without AVX-512).
4. Please also write your **CPU model** in the report. If you see "Illegal instruction", that is the
   CPU problem; tell us.
5. Optional, songs with singing: in Music Studio pick **ACE-Step 1.5 Turbo** (about 4.5 GB), paste a few
   lines of lyrics (use `[verse]` and `[chorus]` lines) and generate 30 seconds. **Pass** if you hear
   singing. The words are not always clear; try another seed if it sounds mumbled. On our AMD card a
   30-second song took about 30 seconds.

## Found a bug that is not in a ticket?

Open a new issue with the **Bug report** template:
<https://github.com/araya-code/ai-store/issues/new/choose>.

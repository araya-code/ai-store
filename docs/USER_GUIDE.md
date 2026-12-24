# AI Store — User Guide

A friendly guide for first-time AI users.

**One word to know:** a *model* is the AI brain you download. Each model does certain jobs, such as writing, drawing, or speaking.

## 1. What AI Store is

AI Store is a free Windows app. It is like a phone app store, but for AI models that run on your own computer.

- **Offline.** After you download a model, everything runs on your PC. Nothing you type, say, or make is uploaded.
- **Private.** No cloud account, no subscription.
- **Free.** AI Store itself is free and for non-commercial use.
- **Models come from Hugging Face**, a public website where AI authors share their work. AI Store downloads them straight from the authors. It does not host or change them.

**Licenses.** Every model has its own license. You see it before you install. Many models are **non-commercial**: you may use them for personal, non-profit fun, but not to make money or for a business. Some have other limits, such as revenue caps or country limits. Check the model page and follow the license.

## 2. Installing and first launch

1. Run `AI Store_<version>_x64-setup.exe` on Windows 11. Nothing else to install.
2. On the first launch, AI Store sets up its own small Python engine (about 15 seconds, plus download time). If setup is interrupted, the next launch repairs it.
3. Read **Before you start**. Tick **I understand and agree**, then click **Continue**.
4. The **Welcome** screen opens in 3 steps:
   - **Step 1:** AI Store checks your PC and shows your tier, graphics card, graphics memory (VRAM = memory on the graphics card), and system memory (RAM).
   - **Step 2:** Pick one or more tasks you want to try first. AI Store shows the model it recommends and the size in GB. Click **Set up**.
   - **Step 3:** Review the choices and click **Open setup** if you want to install them now.
   - You can click **Skip for now** at any step and start later from **Home**.

**What your PC tier means.** AI Store uses the tier to pick models that fit your machine:

| Tier | Your PC | What it means |
| --- | --- | --- |
| Eco | CPU only, or under 6 GB VRAM | Lightweight, fast models. |
| Balanced | 6–11 GB VRAM | Everyday chat, images, and voice tools. |
| High | 12–23 GB VRAM | Large, high-quality models run smoothly. |
| Max | 24 GB+ VRAM (or 64 GB+ unified memory) | The biggest models at top speed. |

You can see your tier at the bottom of the sidebar and in **Settings → This PC**.

## 3. Doing a task in one click

1. Open **Home** and click a task card, such as **Chat & write** or **Make images**.
2. If the model is not on your PC yet, one **permission box** opens. It shows:
   - the model picked for your PC,
   - the total download size and free disk space,
   - each model's license, and a warning if a model is non-commercial.
3. Tick **I accept these models' licenses ... and the AI Store disclaimer**, then click **Set up (X GB)**.
4. Watch the download progress. Some tasks need more than one model; for example, **Dub a video** installs speech-to-text, translation, and voice models together.
5. Click **Start**. AI Store opens the ready-to-use screen for that task. Next time, it opens straight away.

If you want to choose a model yourself, open **Store** from the sidebar. If a studio has no model yet, click **Set up ...** or **Choose a model myself**.

## 4. How to do each task

### Chat

1. On **Home**, click **Chat & write** (or **Chat** in the sidebar).
2. Pick a model and click **Start chat**. The first load takes a moment.
3. Type your question in the chat box that opens. Attach an image if you picked a vision model.
4. Click **Unload** when you are done to free your PC's memory.

The same **Chat** screen is used by **Write code**, **Translate**, and **Read images & documents** (including reading scans and receipts). Each picks a model made for that job.

### Make images

1. On **Home**, click **Make images** → **Image Studio**.
2. In **Describe the image**, type what you want to see. Example: `A cozy pixel-art bakery at dawn, warm light`.
3. Leave **Size**, **Steps**, and **Seed** as they are, or change them (**Seed** blank = random).
4. Click **Generate**. Your picture appears on the right, and recent pictures appear below.

### Edit a photo

1. On **Home**, click **Edit photos** → **Image Studio → Edit a photo** tab.
2. Click **Choose a PNG or JPEG** and pick your photo.
3. Type what to change in **Editing instruction**, or click an example such as `Make it look like a watercolor painting`.
4. Click **Edit**. Compare **Before** and **After**.
5. Click **Download PNG**, or **Edit again** to keep working on the result.

### Make a short video

1. On **Home**, click **Make videos** → **Video Studio**.
2. In **What should happen?**, describe the scene. Optionally choose a start picture to animate.
3. Pick a **Shape** (for example **Landscape 832×480**) and a **Length** (1, 2, 3, or 5 seconds).
4. Click **Make video**. Clips take a few minutes; you can keep using the app meanwhile.
5. Watch the result, or find earlier clips under **Recent videos**.

### Make music

1. Open **Music Studio** in the sidebar. If no music model is installed yet, click **Set up** first.
2. In **Describe your music**, write a genre, a mood and instruments, for example
   *Mellow jazz trio, brushed drums and warm upright bass*.
3. Song models such as ACE-Step also show a **Lyrics** box. Write your own words, with
   `[Verse]` and `[Chorus]` on their own lines, or leave it empty for an instrumental.
   Stable Audio makes instrumentals only and works best with English descriptions.
4. Move the **Length** slider, then click **Generate**. A 30-second instrumental takes a few seconds
   on a good graphics card; full songs take longer.
5. Play the result or download the `.wav` file.

Stable Audio's license is free for personal use and for businesses earning less than USD 1 million a
year; if you publish its music, credit it with "Powered by Stability AI".

### Text to voice

1. On **Home**, click **Text to voice** → **Voice Studio → Text → speech**.
2. Type or paste your text.
3. Choose a **Voice** (grouped by language; pick one that matches your text) and move the **Speed** slider if you like.
4. Click **Speak**. Play the audio or click **Download .wav**.

### Voice to text / subtitles

1. On **Home**, click **Voice to text** → **Voice Studio → Speech → text**.
2. Choose an audio or video file, or click **Record from microphone** and then **Stop recording**.
3. Leave **Language** empty to let the model detect it, or type a code such as `en`, `es`, `hi`. Tick **Translate speech to English** if you want English text.
4. Click **Transcribe**.
5. Read the text on the right. Click **Download .srt** for subtitles or **.txt** for plain text.

### Dub a video

1. On **Home**, click **Dub a video** → **Voice Studio → Translate & dub**.
2. Drop an audio or video file in the box (or click to browse).
3. Choose the **Target language** and a **Voice** (**Automatic** is fine). Use **Original audio** to lower or mute the original sound (0% mutes it).
4. Click **Dub**. AI Store transcribes the speech, translates it on your PC, and speaks each line in time.
5. Download the dubbed **MP4** (or **WAV** for audio) and the translated **Subtitles (.srt)**.

### Clone your own voice

1. On **Home**, click **Clone a voice** → **Voice Studio → Voice cloning**.
2. Add a **5 to 15 second** clip of one person speaking clearly, with no music or noise. Click **Choose a voice clip** or **Record from microphone** (recording stops at 15 seconds).
3. Type the English text you want spoken. Adjust **Speed** if you like.
4. Tick the consent box: **This is my own voice, or I have the speaker's permission to clone it.** The button stays off until you tick it. Adding a new clip asks for consent again.
5. Click **Generate**. Play the audio or click **Download .wav**. Outputs are tagged as AI-generated.

**Only clone your own voice, or a voice you have clear written permission to clone.** Never use it to pretend to be someone else. Always tell listeners the audio is AI-generated.

### Remove backgrounds / depth maps / upscale

1. On **Home**, click **Remove backgrounds**, **Depth maps**, or **Upscale pictures** → **Image Tools**.
2. Switch between **Remove background**, **Depth map**, and **Upscale 4x** at the top of the page.
3. Drop an image in the box or click to choose one.
4. Click the action button (**Remove background**, **Make depth map**, or **Upscale 4x**).
5. Download the result:
   - **Remove background:** transparent **PNG**.
   - **Upscale 4x:** a sharp **PNG**, four times larger.
   - **Depth map:** a **Preview PNG** and a **16-bit PNG** for 3D or game engines. White means near; the depth is relative, not in metres.

## 5. Pipelines

A *pipeline* is a chain of steps where the output of one step becomes the input of the next. For example: write a script → make a picture → read the script aloud. Each model loads only for its step, so long chains fit on smaller PCs.

**Run a ready-made one**

1. Open **Pipelines** in the sidebar (or click a card under **Ready-made workflows** on **Home**). There are 15 ready-made pipelines, including **Podcast intro with voiceover**, **Product ad with voiceover**, **Blog post with cover image**, **Recording to notes**, **Lecture to quiz**, **Idea to video clip**, and **Game art straight into Unity**.
2. Click a pipeline card to open it. If it says **1-click setup**, click **Set up**, accept the permission box, then wait for the models.
3. Fill in the input boxes (text or files). Some have example text already filled in.
4. Click **Run pipeline**. Each step lights up as it runs. Results appear below when it finishes.

**Describe a task, get a pipeline**

1. At the top of **Pipelines**, type what you want in plain English, e.g. `Turn my lecture recording into Hindi notes and read them aloud`.
2. Click **Plan it**. A local chat model designs the steps. Review them before anything runs. Plans work best with a 4B+ chat model.
3. Click **Save pipeline** to keep your planned pipeline under **My pipelines**.

**Customize and save your own**

1. Open a pipeline and click **Customize**, or click **New pipeline** on the **Pipelines** page. No code is needed.
2. Give it a name and description, and add or edit the inputs users will give.
3. For each step, change its type, name, model, or text. Use the arrow buttons to move steps up or down, the trash button to delete a step, and the **+** buttons to add a step.
4. Click a text box in a step, then click an **Insert** token to link it to a user input or an earlier step's output.
5. Click **Save as my pipeline**. It appears under **My pipelines**, where you can open it or click **Delete**.

## 6. Using AI Store from Claude / Gemini / Cursor

Other AI apps can use your offline models through **MCP** (a common way for AI apps to share tools). MCP works only on this PC.

1. Open **Settings → Use AI Store from other AI apps (MCP)**.
2. Copy the snippet for your app:
   - **Claude Desktop / Cursor / VS Code** or **Gemini CLI:** add the shown JSON to your app's MCP config file (`~/.gemini/settings.json` for Gemini CLI).
   - **Claude Code:** run the shown `claude mcp add ai-store -- ...` command.
3. Restart the other AI app. It can now search, install, and run your offline models, pipelines, and exports through AI Store.

The exact command shown in Settings already matches your installation, so use it as-is.

## 7. Sending results to Unity / Godot / Blender

1. Open **Settings → Send results to your apps**.
2. Fill in a **Name**, pick an **App** (**Unity**, **Godot**, **Blender**, or **Folder**), and enter the **Project folder** path. Click **Add**.
3. On a result, click your target's name (the **Send** button), or **Set up Unity / Godot export** if you have not added a target yet.
4. Unity files land in `Assets/AIStore/…` and import automatically. Godot files land in `res://ai_store/…`.

You can add as many targets as you like, and remove one with its trash icon.

## 8. Troubleshooting

**Slow results, or "Too heavy for this PC"**
- Model pages show a fit badge: **Runs great**, **Runs (tight)**, **Runs slowly**, or **Too heavy for this PC**.
- Pick a smaller version of the model in **Store**, or use an easier task. Without a graphics card, models run on the CPU and are slower. Video clips take a few minutes.
- Close other heavy apps while a job runs. You can cancel a running job in its progress box.

**Not enough disk space**
- The permission box shows how much the install needs and how much is free. Leave about 2 GB free beyond the download size.
- Free space by removing models you no longer need (see below), then try again.

**First launch or setup takes a while**
- The first launch installs the engine (about 15 seconds) plus any model downloads. Big models can be several GB.
- A slow or interrupted download is repaired the next time you launch. Just run AI Store again.

**Behind a company proxy**
- Set the Windows environment variable `HTTPS_PROXY` to the proxy address given by your IT team before starting AI Store. Downloads from Hugging Face then use that proxy.

**Where files are saved**
- Results (pictures, audio, subtitles, videos) go to `%LOCALAPPDATA%\AIStore\outputs`. Open that path in File Explorer to see them.
- Models, engines, and app state also live in `%LOCALAPPDATA%\AIStore`.

**How to uninstall a model**
1. Open **My models** in the sidebar. This page shows how much disk space your models use.
2. Click the trash icon next to a model.
3. Click **Remove** to confirm. The model is deleted from your PC. You can download it again anytime.

## 9. Responsible use

- **Voice cloning needs consent.** Only clone your own voice, or someone's voice with their clear permission. Do not impersonate real people; in many countries this is illegal.
- **No deepfakes or deception.** Do not use images, voices, or videos to mislead people or fake what someone said or did. Tell listeners when audio is AI-generated.
- **Respect licenses.** Many models are non-commercial. Check each model's license before using its output for a product, ad, or paid work. Some licenses have revenue caps or region limits.
- **AI Store takes no responsibility.** It only links to models made by others and is provided "as is", without warranty. You are responsible for following the licenses and the law, and for how you use the models and their outputs.

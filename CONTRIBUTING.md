# Contributing to AI Store

Thank you for helping! AI Store is a free, offline app for open-source AI models on Windows.
You do not need to be an expert. Testing on your PC is just as useful as writing code.

## Ways to help

- **Test on your PC.** AI Store has only been tested on one AMD PC so far. If you have an NVIDIA
  card, an Intel GPU, or no GPU, pick an open ticket and follow the
  [testing guide](docs/TESTING.md):
  [needs-testing issues](https://github.com/araya-code/ai-store/issues?q=is%3Aopen+label%3Aneeds-testing).
  It takes 10–30 minutes.
- **Report a bug.** Open an issue and choose the **Bug report** form:
  [new issue](https://github.com/araya-code/ai-store/issues/new/choose).
  Tell us your GPU, VRAM, driver, the backend (`cuda`, `vulkan` or `cpu`), and what you saw.
- **Share model reviews.** Write a review on the model page in the app. Shared reviews on GitHub
  are planned for later; for now, you can also tell us how a model worked on your PC in the
  needs-testing issues.
- **Add a model.** Most new models need only a JSON file, no code. See
  [Add a model in the developer guide](docs/DEVELOPER_GUIDE.md#add-a-model-that-uses-an-existing-runtime-no-code).
- **Fix code.** Read the [developer guide](docs/DEVELOPER_GUIDE.md), then follow the steps below.

## How to make a change

1. **Fork** this repository on GitHub, then clone your fork:
   ```powershell
   git clone https://github.com/<your-name>/ai-store
   cd ai-store
   ```
2. **Make a branch** for your change:
   ```powershell
   git checkout -b my-change
   ```
3. **Read the [developer guide](docs/DEVELOPER_GUIDE.md).** It explains where everything is and
   how to run the app.
4. **Make one change per pull request.** Small pull requests are easier to review and faster to
   merge.
5. **Run the checks:**
   ```powershell
   # Catalog is valid (checks every Hugging Face repo and file)
   uv run --project engine python catalog/tools/build.py

   # UI: type check + build, and lint
   cd app
   npm run build
   npm run lint
   cd ..

   # Engine tests (no GPU or internet needed, about 10 seconds)
   uv run --project engine --group dev pytest engine/tests -q
   ```
   Please also run the app and click through what you changed.
6. **Open a pull request.** Fill in the template: say what you changed, why, what you tested, and
   on which GPU.

## Rules we follow

- **Reuse open-source parts** instead of writing them ourselves. See the table in the
  [README](README.md).
- **Only models that install and work.** Test a model on a real PC before marking it available.
  Untested models stay `"available": false` ("Coming soon").
- **Licenses are always shown, never hidden.** Non-commercial models must keep their warning.
- **Voice cloning always asks for consent.** Do not remove the consent check.
- **Never commit tokens, passwords or `.env` files.**

Thank you for making AI Store better!

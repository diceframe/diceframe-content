# DiceFrame Optional Voice Features

[中文](../zh/voice.md) | English

Voice is not required for a game. This page covers text-to-speech (TTS), voice input (ASR), voice mapping, and troubleshooting.

## Text-to-speech (TTS)

TTS can use browser voices, DiceFrame's built-in offline Kokoro, or another OpenAI-compatible or GPT-SoVITS service. Pick one.

### Start with browser voices

This is the simplest option and downloads no model:

1. Open **System → Settings → Model Routing** and choose Browser / system voice for the TTS role.
2. Open **System → Settings → Voice & Narration**.
3. Enable automatic GM narration if you want it, then save.

The available voices come from the current browser and operating system. When automatic speech is off, public narration can still be played manually from the Play page.

### Use built-in offline Kokoro (4.0.0+, recommended)

No Docker and no separate TTS service are needed:

1. Open **System → Settings → Model Routing** and choose Local Offline Multi-Voice (Kokoro · On-Demand) for the TTS role (the offline Kokoro card is also accessible under **System → Settings → Voice & Narration**).
2. In the Kokoro card, select Download offline voice model. The weights are about 180 MB and are not bundled in installers or images; they are downloaded into the local `data/` directory optionally through the system proxy or a **Custom model mirror / download URL (optional)** (such as `https://hf-mirror.com`, a self-hosted mirror, or a GitHub Release directory), with an official SHA-256 check for every file. Fully offline setups can also use **Install from local ZIP**.
3. If the card shows Runtime needed after the download, select Install offline runtime. This installs sherpa-onnx online; managed Docker installs place it into the container runtime automatically, with no manual `pip`. Installation requires owner confirmation and access to a Python package source.
4. When the status is Ready, open **System → Settings → Voice & Narration** to assign the default, GM, and player voices, then save and test.

Inference runs inside the DiceFrame process and text never leaves your machine. The pack includes 103 speakers across Chinese, English, and several character voices, with no provider or API key. To remove the weights, switch the TTS role to another engine first, then select Uninstall model.

If the one-click runtime install fails, expand Manual install (advanced) in the card and run `pip install sherpa-onnx` in the Python environment that runs DiceFrame. Managed Docker installations should prefer the one-click path; packages installed into a container manually may disappear when the container is recreated.

### Use Edge online voices

Choose Microsoft Edge voices (free) under **System → Settings → Model Routing**. No provider or key is needed, but the machine must be able to reach Microsoft's speech service. Assign individual voices under **System → Settings → Voice & Narration** as usual.

### Use external Kokoro-FastAPI (advanced)

If Docker Desktop is already installed, or you want Kokoro in a separate service, start the open-source Kokoro-FastAPI CPU service:

```powershell
docker run --name diceframe-kokoro -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-cpu:v0.6.0
```

The first run downloads the image and model. Leave the service running, then configure DiceFrame:

1. Open **System → Settings → Model API**, add the service, set Base URL to `http://127.0.0.1:8880/v1`, leave API key empty, and add the model `kokoro`.
2. Open **System → Settings → Model Routing** and assign this provider and `kokoro` to TTS.
3. Install and enable **Kokoro Chinese Voice Presets** from **System → Plugins → Market** or **Install Local Package**. A preset is optional; you can instead enter an existing service Voice ID such as `zf_xiaobei` under **System → Settings → Voice & Narration** (Voice Profiles).
4. In **System → Settings → Voice & Narration**, choose the default, GM, and player voices, then save and test.
5. Once preview works, optionally enable automatic narration.

When DiceFrame itself runs in Docker, `127.0.0.1` refers to the DiceFrame container rather than the host. Use `http://host.docker.internal:8880/v1` in the common desktop setup, or the TTS service name when both containers share a network.

### Use GPT-SoVITS

Start the GPT-SoVITS HTTP API using its own instructions. Save its reachable address and credential, if required, under **System → Settings → Model API**. Then select GPT-SoVITS and that saved provider under **System → Settings → Model Routing**. Manage personal voice profiles under **System → Settings → Voice & Narration**; each needs a reference WAV, an exact transcript, and the prompt language:

- Upload the WAV when DiceFrame and the TTS service can read the same local file.
- For another computer or container, use Server-visible path. The path must be readable from the TTS service itself.

### TTS troubleshooting

- **Connection failed**: with an external service, open its own docs page first and confirm it is running, then check that the Base URL ends in `/v1`.
- **Built-in Kokoro shows Runtime needed**: download the model weights first, then select Install offline runtime. Both steps need network access.
- **Voice not found**: enable the installed preset, or verify that the Voice ID exists in the active TTS server; built-in Kokoro voices are selected directly under **System → Settings → Voice & Narration**.
- **Browser speech works but local speech fails**: this is normally a server, port, or container-network issue. Switching back to Browser voice does not affect saves.
- A remote TTS service receives the public narration that it is asked to speak. Prefer browser voices or built-in offline Kokoro for private sessions, and never expose the admin UI or local TTS port directly to the public internet.

## Voice input (ASR)

Voice input transcribes a recording from the action composer. It requires browser microphone permission and an HTTPS or `localhost` page.

1. In **System → Settings → Model Routing**, open the Speech recognition model card, choose OpenAI-compatible, select a saved provider and model, and save.
2. Open **System → Settings → Voice & Narration** and run **Record test** to verify the endpoint.
3. During play, click the microphone button beside the action composer; the transcript is returned to the input box after recording stops.

The endpoint must support OpenAI's `/v1/audio/transcriptions`; common models include `whisper-1` and `SenseVoice`. Select Off when you do not need voice input; the microphone button is then hidden.

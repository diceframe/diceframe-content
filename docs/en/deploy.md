# Docker and Linux Deployment

[中文](../zh/deploy.md) | English

Docker is optional. If you prefer running DiceFrame directly on your computer, Windows, macOS, and Linux can still start it with:

```bash
pip install -r requirements.txt
python web_server.py
```

When run directly on a desktop OS, `python web_server.py` prints a ready-URL banner at the end of startup and opens the default browser automatically; headless Linux, SSH, Docker, or runs with `TRPG_NO_BROWSER=1` / `--no-browser` skip opening a browser.

The container stores runtime data in `/app/data`; Compose maps it to `./data` in the project directory. Saves, settings, access credentials, and plugin runtime data remain on the host when the image is rebuilt. User-installed plugin source code lives under `/app/data/plugin-packages/` and is preserved with the data volume across image upgrades or container rebuilds; `/app/plugins` holds only built-in and example plugins and is updated with the image.

If only the browser application should be hosted on Cloudflare Pages or another static host while the backend remains on your own device, see [Deploying the WebUI Separately](standalone-webui.md). That mode is optional and does not change the Windows, Linux, or Docker deployment described here.

## Quick Start

Using the published image:

Compose commands must be run from a DiceFrame deployment directory containing `docker-compose.yml`. Clone the repository or download and extract a source archive from GitHub Releases, then enter its root directory:

```bash
git clone --depth 1 https://github.com/diceframe/diceframe.git
cd diceframe
test -f docker-compose.yml
```

For an extracted source archive, replace `cd diceframe` with its actual directory. The final command should produce no output when the directory is correct.

> After starting DiceFrame, add providers under **System → Settings → Model API → AI Providers**, then assign models under **System → Settings → Model Routing**. `.env` configures deployment options such as ports; old AI endpoint/key/model environment variables are no longer activated or automatically converted. See [the user guide](guide.md) for provider setup.

```bash
cp .env.example .env
# Edit .env only for deployment options such as the host port.
docker compose pull
docker compose up -d
```

The default Compose setup and the `latest` tag track stable releases only. Preview builds are also published to GHCR and Docker Hub, but require a full explicit version tag and never replace `latest`:

```bash
docker pull ghcr.io/diceframe/diceframe:4.0.1-beta.1
docker pull falconku/diceframe:4.0.1-beta.1
```

For optional vector memory, 3.3.0+ prefers the **built-in local model**: download and enable it directly under **System → Settings → Model Routing** (restricted networks can configure a **Custom model mirror / download URL** inside the card, still verified by official SHA-256); it runs inside the container and needs no external service (Ollama is no longer required). To keep using an external embedding provider, first save its address, key and model catalog under **System → Settings → Model API**. Then enable Vector Memory under **Model Routing**, select that provider/model, set the maximum input if needed and test the connection. In Docker, an Ollama provider can use `http://host.docker.internal:11434` or another reachable host address; `127.0.0.1` inside the container refers to the container itself. Local providers may leave the key empty. Configure AI roles in the WebUI rather than through old embedding environment variables.

For local speech, switch the TTS role to Local Offline Multi-Voice (Kokoro · On-Demand) under **System → Settings → Model Routing** (also manageable under **System → Settings → Voice & Narration**). The weights are about 180 MB, are not bundled in the image, and are downloaded into the mounted `data/` directory; custom mirror / GitHub Release base URLs and **Install from local ZIP** are both supported. If Runtime needed appears after the download, select Install offline runtime to install sherpa-onnx; managed Docker places it into the container runtime without manual `pip`. Synthesis still runs inside the container with no extra service or address. External options such as Kokoro-FastAPI remain available; see [Optional voice features](voice.md).

Open `http://localhost:9876`. To change the host port:

```env
DICEFRAME_HTTP_PORT=8080
```

Then open `http://localhost:8080`. The internal port remains `9876`, keeping WebUI, plugin-host, and internal API addresses stable.

## Common Commands

Run these commands from the same deployment directory:

```bash
docker compose pull
docker compose up -d
docker compose logs -f
docker compose down
```

`no configuration file provided: not found` is not an image failure; it means the current directory has no Compose file. Change to the original deployment directory and verify that `docker-compose.yml` exists. If the container was originally created with `docker run` or a NAS container manager, these Compose commands do not apply. Preserve the original ports, environment variables, and `data` mount, pull the new image, and recreate the container through the original deployment method.

To rebuild an image after changing the local source:

```bash
docker compose up -d --build
docker compose build --no-cache
```

Managed-update-capable Docker/NAS installations with a compatible Python/system runtime can apply ordinary application updates (as well as frontend UI bundle hot updates) from **System → Settings → About & Maintenance**; failed candidate validation restores the previous program and its readable data. Legacy baseline images or base-runtime changes require pulling an image and recreating the container with its original `data/` mount, ports, and environment. Back up the complete `data/` directory, including `data/_updater`, before upgrading. See [Application Updates](https://github.com/diceframe/diceframe/blob/main/docs/en/updates.md) for installation-specific steps, retained datasets, and rollback behavior.

## Data and Secrets

- `./data` is runtime storage and is excluded by `.gitignore` and `.dockerignore`.
- `.env` contains machine-specific deployment settings and is also excluded.
- `.env.example` is public and must not contain real API keys, tokens, group IDs, or private addresses.
- Without `TRPG_ACCESS_TOKEN`, DiceFrame generates an initial access password in `./data/access_token.txt`. If you first open the WebUI directly via host loopback (`http://localhost:9876` without reverse-proxy forwarding headers), the login page also lets you set your own password immediately; remote or NAS IP first access still uses `./data/access_token.txt` or `TRPG_ACCESS_TOKEN`.
- To reset a forgotten WebUI password, create `./data/reset_access_password.txt`, put the new password inside, and restart. DiceFrame removes the file after a successful reset.

## QQ / NapCat

The Docker deployment uses the same built-in plugin host. When enabled, the built-in `QQ / OneBot` plugin (ID `qq-napcat`, compatible with NapCat, SnowCatQQ, SnowLuma, and Lagrange over OneBot v11/v12) runs as a child process inside the main service container.

1. Start the WebUI with `docker compose up -d`.
2. Enable `QQ / OneBot (NapCat · SnowCatQQ)` under **System → Plugins → Installed**.
3. For Forward WS with a runtime outside the container, use a host or NAS address reachable from the container for `NAPCAT_HOST` and `NAPCAT_PORT` (or `NAPCAT_WS_URL`). For Reverse WS (`NAPCAT_CONNECTION_MODE=reverse_ws`), bind `NAPCAT_HOST=0.0.0.0` and publish the listening port in Compose so the OneBot runtime can connect in.

The built-in QQ plugin does not require a manually entered DiceFrame Bot API Token. DiceFrame generates and persists it. An external MaiBot bridge copies the value from **System → Settings → Online & Integrations → Bot API**.

Optional initial values:

```env
# Optional fixed global Bot API Token; leave empty for automatic generation.
TRPG_BOT_TOKEN=
NAPCAT_HOST=192.168.1.10
NAPCAT_PORT=3001
NAPCAT_TOKEN=
# Optional: auto | onebot11 | onebot12 (default: auto)
NAPCAT_PROTOCOL=auto
# Optional: forward_ws | reverse_ws (default: forward_ws)
NAPCAT_CONNECTION_MODE=forward_ws
# Optional: full Forward WS URL (e.g. ws://192.168.1.10:3001/onebot/v12) or Reverse WS path (default: /onebot/ws)
NAPCAT_WS_URL=
NAPCAT_REVERSE_WS_PATH=/onebot/ws
# Optional: auto (real-time SSE + poll fallback) | sse | poll
NAPCAT_SYNC_MODE=auto
```

Inside Linux containers, `127.0.0.1` refers to the container itself. For a runtime on the host, Forward WS should use the host LAN address or `host.docker.internal`; Reverse WS should listen on `0.0.0.0` with its port published.

## Using Desktop and Docker Data

Direct desktop use reads the project's `data/`; Compose maps the same `./data`. Switching between them therefore keeps the same saves and settings.

For a separate Docker environment:

```bash
TRPG_DATA_DIR=./data-docker docker compose up
```

or change the Compose volume:

```yaml
volumes:
  - ./data-docker:/app/data
```

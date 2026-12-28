# Docker, NAS & Linux Deployment Guide

[中文](../zh/deploy.md) | English

This step-by-step guide walks you through deploying DiceFrame on a **Linux VPS, NAS (Synology / fnOS / QNAP / UGREEN / Unraid / 1Panel), or Linux desktop/server**, including first-time login, HTTPS reverse proxy, updates, and troubleshooting.

> **Just want to play on your own Windows or macOS computer?** Download the desktop or portable build from [GitHub Releases](https://github.com/diceframe/diceframe/releases) — you do not need Docker.

---

## Choose Your Deployment Method

| Environment / Goal | Recommended Method | Default Port | Highlights |
|---|---|---:|---|
| Linux VPS / machine with Docker | **Option 1: Docker Compose (Recommended)** | `9876` | **No `git clone` required**, ready in 3 minutes, supports in-app managed updates & rollback |
| Synology / fnOS / QNAP / UGREEN / Unraid / 1Panel | **Option 2: NAS UI / `docker run`** | `9876` | Point-and-click form or single command; saves stay on the host volume |
| Lightweight Linux server without Docker | **Option 3: Native Python + `systemd`** | `18000` | Run directly in a Python virtualenv as a background service |
| Host only the static WebUI on Cloudflare Pages | [Deploying the WebUI Separately](standalone-webui.md) | Backend port | Optional static frontend; works with any backend setup on this page |

---

## Option 1: Docker Compose (Recommended, 3-Minute Setup)

You only need an empty folder and a `docker-compose.yml` file — **no need to clone the entire repository**.

### Step 1: Verify Docker & Compose

```bash
docker --version
docker compose version
```

If either command is missing, install Docker Engine first via the [official Docker documentation](https://docs.docker.com/engine/install/).

### Step 2: Create a Folder and `docker-compose.yml`

```bash
mkdir -p ~/diceframe && cd ~/diceframe
```

Create `docker-compose.yml` with the following contents:

```yaml
name: diceframe

services:
  web:
    # Official GHCR image; for NAS registries or Docker Hub mirrors, prefer: falconku/diceframe:latest
    image: ghcr.io/diceframe/diceframe:latest
    container_name: diceframe-web
    restart: unless-stopped
    ports:
      # Left: host port (change if needed, e.g. 8080); Right: container port (keep 9876)
      - "9876:9876"
    extra_hosts:
      # Lets the container reach host services (Ollama, NapCat, proxy) via host.docker.internal
      - "host.docker.internal:host-gateway"
    environment:
      TZ: "Asia/Shanghai"
      # Recommended on remote servers/NAS: set your own login password here.
      # Leave blank to auto-generate one into ./data/access_token.txt on first start.
      TRPG_ACCESS_TOKEN: ""
      # Optional outbound HTTP proxy, e.g. http://host.docker.internal:7890
      TRPG_PROXY_URL: ""
    volumes:
      # All saves, settings, credentials, user-installed plugins, and updater data live here
      - ./data:/app/data
```

> **Note:** When using the published image standalone, **only mount `./data:/app/data`**. Do not mount an empty `./plugins:/app/plugins` directory. Built-in example plugins are bundled with the image, and user-installed plugins are stored under `./data/plugin-packages/` so they persist across upgrades.

### Step 3: Pull and Start

```bash
docker compose pull
docker compose up -d
```

Check startup logs until the ready banner appears:

```bash
docker compose logs -f
```

Press `Ctrl + C` to exit log streaming (the container keeps running in the background).

### Step 4: Open the WebUI and Sign In

Open in your browser:

```text
http://<your-server-ip-or-localhost>:9876
```

- **Opening locally via `http://localhost:9876`**: If `TRPG_ACCESS_TOKEN` is unset, the login page guides you to create your own password directly.
- **Opening remotely via server / NAS IP**:
  - Use the `TRPG_ACCESS_TOKEN` you set in Step 2; or
  - If you left it blank, read the generated initial token on the host:

```bash
cat ~/diceframe/data/access_token.txt
```

<details>
<summary>Advanced: Building from a cloned repository or using bundled TLS override files</summary>

Clone the repository and start from its root directory:

```bash
git clone --depth 1 https://github.com/diceframe/diceframe.git
cd diceframe
cp .env.example .env
# Edit .env for host port, TRPG_ACCESS_TOKEN, or TLS options
docker compose pull
docker compose up -d
```

To rebuild locally after modifying source files:

```bash
docker compose up -d --build
```

</details>

---

## Option 2: NAS Container UI / One-Line `docker run`

Works for **Synology Container Manager, fnOS, QNAP Container Station, UGREEN, Unraid, and 1Panel**.

### NAS UI Field Reference

| Field | Value | Notes |
|---|---|---|
| **Image** | `falconku/diceframe:latest` | **Recommended for NAS** — searchable directly on Docker Hub in NAS container UIs and works with registry mirrors; GHCR alternative: `ghcr.io/diceframe/diceframe:latest` |
| **Port Mapping** | Host `9876` → Container `9876` (TCP) | Host port can be changed (e.g. `8080`); keep container port `9876` |
| **Volume Mount** | Host `/your/path/diceframe/data` → Container `/app/data` | **Required** (read/write); stores all saves, settings & plugins |
| **Environment** | `TZ=UTC` (or your IANA timezone) | Controls log timestamps |
| **Environment (Recommended)** | `TRPG_ACCESS_TOKEN=your-password` | Lets you sign in immediately from any remote browser |
| **Restart Policy** | `unless-stopped` (or Always) | Automatically starts after NAS reboot |

### Or Start With a Single `docker run` Command

```bash
mkdir -p ~/diceframe/data

docker run -d \
  --name diceframe-web \
  --restart unless-stopped \
  -p 9876:9876 \
  -v ~/diceframe/data:/app/data \
  --add-host=host.docker.internal:host-gateway \
  -e TZ=UTC \
  -e TRPG_ACCESS_TOKEN="replace-with-your-password" \
  falconku/diceframe:latest
```

Then visit `http://<your-nas-or-server-ip>:9876`.

---

## Option 3: Native Linux Deployment (Without Docker)

Requires **Python 3.11+**.

### Step 1: Download & Install Dependencies

Download and extract the latest source archive from [GitHub Releases](https://github.com/diceframe/diceframe/releases) (or clone the repo):

```bash
git clone --depth 1 https://github.com/diceframe/diceframe.git ~/diceframe
cd ~/diceframe

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 2: Test Run

```bash
TRPG_NO_BROWSER=1 python web_server.py
```

- Native runs listen on `0.0.0.0:18000` by default (override with `TRPG_WEB_PORT`).
- Desktop launches auto-open the default browser; headless Linux, SSH, Docker, or `--no-browser` / `TRPG_NO_BROWSER=1` skip opening a browser.
- Verify `http://<server-ip>:18000` loads, then press `Ctrl + C`.

### Step 3: Run in Background With `systemd`

Create `/etc/systemd/system/diceframe.service` (replace `<user>` and paths with your actual user/directory):

```ini
[Unit]
Description=DiceFrame Web Server
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=<user>
WorkingDirectory=/home/<user>/diceframe
Environment=TRPG_NO_BROWSER=1
Environment=TRPG_WEB_PORT=18000
Environment=TRPG_ACCESS_TOKEN=replace-with-your-password
ExecStart=/home/<user>/diceframe/.venv/bin/python /home/<user>/diceframe/web_server.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now diceframe
sudo systemctl status diceframe
```

Stream logs with `journalctl -u diceframe -f`.

---

## First-Login Setup (3 Quick Steps)

AI connections are configured inside the WebUI — **legacy AI endpoint/key environment variables in `.env` are no longer supported**.

1. **Add an AI Provider**: Go to **System → Settings → Model API → AI Providers**, choose a preset or enter Base URL + API Key, save, and fetch/add models.
2. **Assign Your Primary Model**: Go to **System → Settings → Model Routing**, pick your primary model, test the connection, and save.
3. **Optional Memory & Local Voice**:
   - **Vector Memory**: In **System → Settings → Model Routing**, the built-in local embedding model (~24 MB) runs directly inside the container with no external service required (custom mirror URL supported). If you prefer external Ollama on the host, set Base URL to `http://host.docker.internal:11434` (API key can stay empty).
   - **Offline Voice (Kokoro)**: Enable **Kokoro** under **Model Routing** or **Voice & Speech** (~180 MB downloaded into mounted `data/`). If it prompts to install the offline runtime, click the one-click install button — managed Docker installs `sherpa-onnx` automatically inside the runtime without manual `pip`.

See the [User Guide](guide.md) and [Voice Features](voice.md) for full configuration details.

---

## Public Domain & HTTPS Reverse Proxy (Recommended)

For public access — especially if players connect from phones or use microphone/voice features that require HTTPS — put Caddy or Nginx in front of DiceFrame.

### Caddy (Automatic HTTPS in 4 Lines)

Add to `/etc/caddy/Caddyfile`:

```caddyfile
dice.example.com {
    reverse_proxy 127.0.0.1:9876 {
        flush_interval -1
    }
}
```

Reload with `sudo systemctl reload caddy`. `flush_interval -1` ensures SSE streaming outputs smoothly token by token.

### Nginx

```nginx
server {
    listen 443 ssl http2;
    server_name dice.example.com;

    ssl_certificate     /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;

    # Allow uploading modules, portraits, and battlemaps
    client_max_body_size 100m;

    location / {
        proxy_pass http://127.0.0.1:9876;
        proxy_http_version 1.1;

        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support
        proxy_set_header Upgrade           $http_upgrade;
        proxy_set_header Connection        "upgrade";

        # Critical: disable buffering so SSE streaming does not stall
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }
}
```

> **Built-in TLS option:** If you deploy from the full repository Compose files, you can also enable built-in Let's Encrypt (`TRPG_TLS_MODE=lets_encrypt`) with `docker-compose.acme-challenge.yml` (requires public port 80 mapped to host port 80; see `.env.example`).

---

## Maintenance: Backups, Updates & Password Reset

### 1. Backing Up Data

Everything persistent lives inside the mounted `./data` directory: saves, settings, credentials, user-installed plugins (`data/plugin-packages/`), and managed-update metadata (`data/_updater/`).

- Stop the service (`docker compose stop`), archive the **entire `./data` directory**, then start it back up.
- **Do not exclude or manually delete `data/_updater/`** — managed Docker keeps versioned data bindings and rollback snapshots there.

### 2. Updating DiceFrame

**Regular app updates (easiest, inside WebUI):**

- Go to **System → Settings → About & Maintenance** to check for and apply updates directly.
- Managed Docker performs health checks and automatically rolls back on failure; frontend-only UI bundles can also hot-update on the same page without restarting.

**Pulling a new Docker image (base runtime upgrades or manual updates):**

- **Docker Compose** (run inside the directory containing `docker-compose.yml`):

```bash
cd ~/diceframe
docker compose pull
docker compose up -d
```

- **NAS UI / `docker run`**: Pull the new image and recreate the container while keeping the same ports, environment variables, and `/app/data` mount.
- **Specific or preview tags**: `latest` tracks stable releases only. Pin explicit version tags (e.g. `falconku/diceframe:5.0.8` or `ghcr.io/diceframe/diceframe:5.0.8`) when targeting a specific or preview release.

For detailed rollback and migration semantics, see [Application Updates](https://github.com/diceframe/diceframe/blob/main/docs/en/updates.md).

### 3. Resetting a Forgotten Password

Create `reset_access_password.txt` inside the mounted `data/` directory containing your new password, then restart:

```bash
echo "your-new-password" > ~/diceframe/data/reset_access_password.txt
docker compose restart
```

DiceFrame applies the new password on startup and automatically deletes the file.

### 4. Common Docker Compose Commands

Run inside your deployment directory (e.g. `~/diceframe`):

```bash
docker compose ps          # Check container status
docker compose logs -f     # Follow live logs
docker compose restart     # Restart container
docker compose down        # Stop & remove container (preserves ./data)
docker compose pull && docker compose up -d   # Pull latest image & recreate
```

---

## Advanced Configuration

### Useful Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `TRPG_ACCESS_TOKEN` | Auto-generated | Fixed WebUI password; leave blank to generate into `data/access_token.txt` |
| `TZ` | `Asia/Shanghai` | Timezone for logs and schedules (e.g. `UTC`, `Europe/Berlin`) |
| `TRPG_PROXY_URL` | Empty | Outbound HTTP proxy, e.g. `http://host.docker.internal:7890` |
| `TRPG_WEB_CORS_ORIGINS` | Empty | Comma-separated allowed origins for standalone WebUI |
| `TRPG_WEB_PORT` | `9876` (Docker) / `18000` (Native) | Listening port |
| `TRPG_NO_BROWSER` | Empty | Set `1` to disable auto-opening a browser |
| `DICEFRAME_HTTP_PORT` | `9876` | Host port mapping in the repository's `docker-compose.yml` |

### QQ / OneBot Integration (NapCat, SnowCatQQ, etc.)

The Docker image runs the same built-in plugin host as desktop builds. When you enable the built-in `QQ / OneBot` plugin (`qq-napcat`, compatible with NapCat, SnowCatQQ, SnowLuma, Lagrange, etc. over OneBot v11/v12), the bot runs as a child process inside the container:

1. Start DiceFrame and enable `QQ / OneBot (NapCat · SnowCatQQ)` under **System → Plugins → Installed**.
2. Configure connection settings in the plugin config modal (or pass `NAPCAT_HOST`, `NAPCAT_PORT`, `NAPCAT_TOKEN`, `NAPCAT_PROTOCOL`, `NAPCAT_CONNECTION_MODE`, `NAPCAT_WS_URL`):
   - **Forward WS**: If the OneBot client runs on the host, point to `host.docker.internal` or the host's LAN IP (**not `127.0.0.1`**).
   - **Reverse WS**: Bind the plugin listener to `0.0.0.0` and publish that port in `docker-compose.yml`.
3. The built-in plugin auto-generates its internal Bot API token. For external bridges (e.g. MaiBot), copy the token from **System → Settings → Multiplayer & Integrations → Bot API**.

### Sharing or Separating Data Between Native PC & Docker

Native runs read `./data` and Docker Compose mounts `./data:/app/data`, so you can switch between them using the same saves (never run both simultaneously against the same directory). To isolate them, mount `./data-docker:/app/data` instead.

---

## Troubleshooting (FAQ)

**1. The container is `Up`, but `http://<server-ip>:9876` won't load.**
- Most often the cloud security group or host firewall (`ufw` / `firewalld`) is blocking TCP `9876` (or `18000` for native runs). Open the port in both your cloud console and OS firewall.

**2. Remote login asks for a password I never set.**
- Self-service password setup only runs on direct local `http://localhost` access. For remote/NAS access, read the generated password via `cat ~/diceframe/data/access_token.txt` or set `TRPG_ACCESS_TOKEN` and restart.

**3. `docker compose` fails with `no configuration file provided: not found`.**
- You are not in the directory containing `docker-compose.yml` (`cd ~/diceframe` first). If you originally created the container via a NAS UI or `docker run`, recreate it through that same tool instead of running Compose commands.

**4. The container cannot connect to Ollama, a proxy, or NapCat running on the host.**
- Inside Linux Docker, `127.0.0.1` refers to the container itself. Use `host.docker.internal` (with `extra_hosts: ["host.docker.internal:host-gateway"]`) or the host's LAN IP, and make sure the host service listens on `0.0.0.0`.

**5. Behind Nginx, AI replies stall and then appear all at once.**
- Nginx is buffering the SSE stream. Add `proxy_buffering off;` and `proxy_cache off;` to your `location /` block and reload Nginx.

**6. Pulling `ghcr.io/diceframe/diceframe:latest` times out.**
- Switch the image to Docker Hub (`falconku/diceframe:latest`) or configure a Docker registry mirror.

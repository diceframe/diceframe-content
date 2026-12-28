# Docker / NAS / Linux 部署教程

中文 | [English](../en/deploy.md)

本教程面向**云服务器（VPS）、NAS（群晖 / 飞牛 fnOS / 威联通 / 绿联 / Unraid / 1Panel）以及 Linux 宿主机**用户，按步骤带你把 DiceFrame 跑起来并完成首次登录与公网反代。

> **只打算在自己电脑（Windows / macOS）上玩？** 直接前往 [GitHub Releases](https://github.com/diceframe/diceframe/releases) 下载对应桌面版或便携版即可，不需要折腾 Docker。

---

## 先选对部署方式

| 你的设备 / 场景 | 推荐方式 | 默认访问端口 | 特点 |
|---|---|---:|---|
| Linux 云服务器 / 装了 Docker 的电脑 | **方式一：Docker Compose（推荐）** | `9876` | **无需克隆源码**，3 分钟启动，后续可一键更新与自动回滚 |
| 群晖 / 飞牛 / 威联通 / 绿联 / Unraid / 1Panel | **方式二：NAS 面板 / `docker run`** | `9876` | 图形界面填表或单条命令跑起来，存档留在宿主机目录 |
| 内存紧张、不想装 Docker 的 Linux 服务器 | **方式三：Python 原生 + `systemd`** | `18000` | 直接跑源码包，配合 `systemd` 开机自启 |
| 想把前端挂在 Cloudflare Pages、后端留本地 | [独立部署 WebUI](standalone-webui.md) | 视后端而定 | 纯前端静态托管，不影响本页任何后端部署方式 |

---

## 方式一：Docker Compose 部署（推荐，3 分钟上手）

只需要一个空目录和一份 `docker-compose.yml`，**不需要 `git clone` 整个源码仓库**。

### 第 1 步：确认已安装 Docker

```bash
docker --version
docker compose version
```

两条命令都能正常输出版本号即可继续（如未安装，可先参考 [Docker 官方安装文档](https://docs.docker.com/engine/install/)）。

### 第 2 步：创建部署目录与 `docker-compose.yml`

```bash
mkdir -p ~/diceframe && cd ~/diceframe
```

在当前目录新建 `docker-compose.yml`，复制以下内容：

```yaml
name: diceframe

services:
  web:
    # 官方镜像：GHCR 为 ghcr.io/diceframe/diceframe:latest
    # NAS 或国内服务器更推荐直接用 Docker Hub 源（便于检索与配置镜像加速）：falconku/diceframe:latest
    image: ghcr.io/diceframe/diceframe:latest
    container_name: diceframe-web
    restart: unless-stopped
    ports:
      # 左侧为宿主机访问端口（可按需改成 8080 等），右侧容器内端口固定为 9876
      - "9876:9876"
    extra_hosts:
      # 让容器内可通过 host.docker.internal 访问宿主机上的 Ollama / NapCat 等服务
      - "host.docker.internal:host-gateway"
    environment:
      TZ: "Asia/Shanghai"
      # 远程/云服务器部署建议提前写一个固定登录密码；留空则首次启动自动生成到 ./data/access_token.txt
      TRPG_ACCESS_TOKEN: ""
      # 可选：访问外网模型 API 需要代理时填写，例如 http://host.docker.internal:7890
      TRPG_PROXY_URL: ""
    volumes:
      # 所有存档、设置、访问凭据、用户安装的插件及自动更新数据都保存在 ./data
      - ./data:/app/data
```

> **提示**：单独使用官方镜像时，**只需挂载 `./data:/app/data`**，不要额外挂载一个空的 `./plugins:/app/plugins`。内置示例插件随镜像自动释放，用户安装的插件会自动保存在 `./data/plugin-packages/` 中，升级容器不会丢失。

### 第 3 步：拉取镜像并启动

```bash
docker compose pull
docker compose up -d
```

查看启动日志，确认服务已经就绪：

```bash
docker compose logs -f
```

看到打印出监听 `9876` 端口的访问横幅后，按 `Ctrl + C` 退出日志查看（容器会继续在后台运行）。

### 第 4 步：打开网页并完成首次登录

在浏览器中访问：

```text
http://<你的服务器IP或localhost>:9876
```

- **本机直接打开（`http://localhost:9876`）**：若未设置 `TRPG_ACCESS_TOKEN`，登录页会直接引导你自定义访问密码，设完即进。
- **远程服务器 / NAS IP 打开**：
  - 如果第 2 步填了 `TRPG_ACCESS_TOKEN`，直接用该密码登录；
  - 如果留空，在服务器上查看自动生成的初始密码：

```bash
cat ~/diceframe/data/access_token.txt
```

<details>
<summary>进阶：如果你克隆了源码仓库，打算自己修改代码或使用内置 TLS 叠加文件</summary>

克隆仓库并进入根目录（确认 `docker-compose.yml` 存在）：

```bash
git clone --depth 1 https://github.com/diceframe/diceframe.git
cd diceframe
cp .env.example .env
# 按需编辑 .env 中的 DICEFRAME_HTTP_PORT、TRPG_ACCESS_TOKEN 等部署项
docker compose pull
docker compose up -d
```

修改本地源码后自行构建镜像：

```bash
docker compose up -d --build
```

</details>

---

## 方式二：NAS 图形界面 / 单条 `docker run` 部署

适用于 **群晖 Container Manager、飞牛 fnOS、威联通 Container Station、绿联、Unraid、1Panel** 等带图形界面的容器面板。

### NAS 面板填写对照表

| 配置项 | 填写内容 | 说明 |
|---|---|---|
| **镜像（Image）** | `falconku/diceframe:latest` | **NAS 首选 Docker Hub 官方源**，在面板“注册表/镜像仓库”里直接搜 `falconku/diceframe` 即可下载，也更易配合镜像加速；海外环境也可用 `ghcr.io/diceframe/diceframe:latest` |
| **端口映射（Ports）** | 宿主机 `9876` → 容器 `9876`（TCP） | 宿主机端口可改（如 `8080`），容器端口保持 `9876` |
| **存储卷（Volumes）** | 宿主机 `/你的路径/diceframe/data` → 容器 `/app/data` | **必填**，确保读写权限，所有存档和插件都在里面 |
| **环境变量（Env）** | `TZ=Asia/Shanghai` | 日志与定时任务时区 |
| **环境变量（Env，强烈建议）** | `TRPG_ACCESS_TOKEN=你的密码` | 省去进 NAS 文件管理器找 `access_token.txt` |
| **重启策略（Restart）** | `unless-stopped`（或“总是重启”） | NAS 重启后自动拉起 |

### 或者直接用一条 `docker run` 启动

```bash
mkdir -p ~/diceframe/data

docker run -d \
  --name diceframe-web \
  --restart unless-stopped \
  -p 9876:9876 \
  -v ~/diceframe/data:/app/data \
  --add-host=host.docker.internal:host-gateway \
  -e TZ=Asia/Shanghai \
  -e TRPG_ACCESS_TOKEN="请替换为你自己的登录密码" \
  falconku/diceframe:latest
```

启动后访问 `http://<你的NAS或服务器IP>:9876`，输入刚才设置的密码登录即可。

---

## 方式三：Linux 原生部署（不装 Docker）

适合低配 VPS 或不希望引入 Docker 的 Linux 服务器，需要 **Python 3.11 或更高版本**。

### 第 1 步：获取代码并安装依赖

前往 [GitHub Releases](https://github.com/diceframe/diceframe/releases) 下载最新源码包并解压（或直接 `git clone`）：

```bash
git clone --depth 1 https://github.com/diceframe/diceframe.git ~/diceframe
cd ~/diceframe

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 第 2 步：试运行确认端口通畅

```bash
TRPG_NO_BROWSER=1 python web_server.py
```

- 原生运行默认监听 `0.0.0.0:18000`（可通过 `TRPG_WEB_PORT=9876` 更改）。
- 桌面环境运行会自动弹浏览器；服务器、SSH、无头 Linux 或传入 `--no-browser` / `TRPG_NO_BROWSER=1` 时不会尝试打开浏览器。
- 访问 `http://<服务器IP>:18000` 确认登录页正常打开后，按 `Ctrl + C` 停止试运行。

### 第 3 步：配置 `systemd` 后台常驻与开机自启

新建服务文件 `/etc/systemd/system/diceframe.service`（注意把 `你的用户名` 和路径替换成实际值）：

```ini
[Unit]
Description=DiceFrame Web Server
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=你的用户名
WorkingDirectory=/home/你的用户名/diceframe
Environment=TRPG_NO_BROWSER=1
Environment=TRPG_WEB_PORT=18000
Environment=TRPG_ACCESS_TOKEN=请替换为你自己的登录密码
ExecStart=/home/你的用户名/diceframe/.venv/bin/python /home/你的用户名/diceframe/web_server.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now diceframe
sudo systemctl status diceframe
```

查看实时日志：`journalctl -u diceframe -f`。

---

## 首次登录后的 3 步必做配置

DiceFrame 的 AI 连接全部在 WebUI 内配置，**不需要、也不再支持在 `.env` 里填旧的 AI 地址或密钥环境变量**。

1. **添加 AI 服务商**：打开 **系统 → 设置 → 模型接口**，在“AI 服务商”中选一个常用预设（或手动填 Base URL 与 API Key），点击保存并拉取模型目录。
2. **分配主模型**：打开 **系统 → 设置 → 模型配置**，选择刚才保存的服务商与主模型，点击“测试连接”确认通畅后保存。
3. **按需开启记忆与语音（可选）**：
   - **长期向量记忆**：在 **系统 → 设置 → 模型配置** 的向量记忆卡片中，首选**内置本地模型**（约 24 MB，直接容器内运行，无需 Ollama；网络受限可填自定义镜像地址）。如果使用宿主机上的外部 Ollama，Base URL 填 `http://host.docker.internal:11434`（密钥可留空）。
   - **本地离线语音（Kokoro）**：在 **系统 → 设置 → 模型配置** 或 **语音与朗读** 中切换“本地离线多音色（Kokoro）”并按需下载（约 180 MB，保存在挂载的 `data/` 中）；若提示“待装运行时”，直接点“一键安装离线运行时”即可，托管 Docker 会自动装好，无需手动 `pip`。

更详细的模型与语音说明见[用户手册](guide.md)与[语音功能](voice.md)。

---

## 公网域名与 HTTPS 反向代理（推荐）

如果你准备用域名公网访问，或想让队友在手机浏览器里正常使用**语音输入 / 麦克风 / 联机**等需要安全上下文（HTTPS）的功能，推荐在 DiceFrame 前面套一层反向代理。

### 方案 A：Caddy（最省心，自动申请 HTTPS 证书）

安装 Caddy 后，在 `/etc/caddy/Caddyfile` 写入 4 行（假设 Docker 跑在 `9876` 端口）：

```caddyfile
dice.example.com {
    reverse_proxy 127.0.0.1:9876 {
        flush_interval -1
    }
}
```

重载配置 `sudo systemctl reload caddy` 即可自动拿到 Let's Encrypt 证书。`flush_interval -1` 确保 AI 剧情流式输出（SSE）实时逐字推送。

### 方案 B：Nginx

```nginx
server {
    listen 443 ssl http2;
    server_name dice.example.com;

    ssl_certificate     /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;

    # 允许上传模组包、立绘与地图素材
    client_max_body_size 100m;

    location / {
        proxy_pass http://127.0.0.1:9876;
        proxy_http_version 1.1;

        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 支持 WebSocket
        proxy_set_header Upgrade           $http_upgrade;
        proxy_set_header Connection        "upgrade";

        # 关键：关闭缓冲，避免 AI 流式输出（SSE）整段卡住后才一次性吐出
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }
}
```

> **不想额外装 Nginx / Caddy？** 使用仓库完整 `docker-compose.yml` 时，也支持通过 `.env` 配置内置 `TRPG_TLS_MODE=lets_encrypt` 并叠加 `docker-compose.acme-challenge.yml` 自动申请证书（要求公网 80 端口可达宿主机 80 端口，具体变量注释见仓库 `.env.example`）。

---

## 日常运维：更新、备份与重置密码

### 1. 备份数据（最重要）

所有需要保留的东西都在挂载出来的 `./data` 目录里：存档、配置、密码、用户插件（`data/plugin-packages/`）以及托管更新的数据版本记录（`data/_updater/`）。

- **备份方法**：先暂停服务（`docker compose stop`），打包整个 `./data` 目录后再启动。
- **切勿排除或手动删掉 `data/_updater/`** 里的目录，托管 Docker 的数据指针与回滚副本保存在里面。

### 2. 更新 DiceFrame

**日常小版本 / 常规升级（推荐，不用碰命令行）：**

- 直接在 WebUI 进入 **系统 → 设置 → 关于与维护**，点击版本更新区的检查与一键应用即可。
- 托管 Docker 会在容器内自动校验、切换并在启动异常时自动回滚；纯前端界面也支持在同一页面热更新，无需重启容器。

**拉取最新 Docker 镜像（升级底层 Python/系统运行时或手动换版本）：**

- **Docker Compose 部署**（必须在含 `docker-compose.yml` 的目录执行）：

```bash
cd ~/diceframe
docker compose pull
docker compose up -d
```

- **NAS 面板 / `docker run` 部署**：保留原来的端口、环境变量和 `/app/data` 挂载，拉取最新镜像后重新创建容器即可。
- **拉取指定版本 / 预览版**：`latest` 只跟随正式版；如需指定版本或体验预览版，把镜像标签写成具体版本号（例如 `falconku/diceframe:5.0.8` 或 `ghcr.io/diceframe/diceframe:5.0.8`）。

更详细的版本回滚与数据迁移规则见[应用更新说明](https://github.com/diceframe/diceframe/blob/main/docs/zh/updates.md)。

### 3. 忘记 WebUI 登录密码怎么办

在宿主机挂载出来的 `data/` 目录里新建一个文本文件 `reset_access_password.txt`，在里面写上你的新密码，然后重启容器或服务：

```bash
echo "你的新密码" > ~/diceframe/data/reset_access_password.txt
docker compose restart
```

重启并重置成功后，DiceFrame 会自动删除 `reset_access_password.txt`。

### 4. 常用 Docker Compose 命令速查

以下命令都需要在存放 `docker-compose.yml` 的目录（如 `~/diceframe`）中执行：

```bash
docker compose ps          # 查看容器运行状态
docker compose logs -f     # 实时查看运行日志
docker compose restart     # 重启服务
docker compose down        # 停止并移除容器（不会删除 ./data 数据）
docker compose pull && docker compose up -d   # 拉取最新镜像并重建
```

---

## 进阶配置

### 常用环境变量速查

| 变量名 | 默认值 | 说明 |
|---|---|---|
| `TRPG_ACCESS_TOKEN` | 自动生成 | 固定 WebUI 登录密码；留空则首次生成到 `data/access_token.txt` |
| `TZ` | `Asia/Shanghai` | 运行日志与定时任务时区（如 `Europe/Berlin`） |
| `TRPG_PROXY_URL` | 空 | 出站 HTTP 代理，如 `http://host.docker.internal:7890` |
| `TRPG_WEB_CORS_ORIGINS` | 空 | 独立部署前端时允许的跨域来源，逗号分隔 |
| `TRPG_WEB_PORT` | Docker `9876` / 原生 `18000` | 服务监听端口 |
| `TRPG_NO_BROWSER` | 空 | 设为 `1` 禁止桌面启动时自动弹浏览器 |
| `DICEFRAME_HTTP_PORT` | `9876` | 仅仓库自带 `docker-compose.yml` 使用，控制宿主机映射端口 |

### 接入 QQ / OneBot（NapCat · SnowCatQQ 等）

Docker 版内置完整插件宿主，启用内置 `QQ / OneBot` 插件（ID `qq-napcat`，兼容 NapCat、SnowCatQQ 雪猫、SnowLuma、Lagrange 等 OneBot v11/v12 协议端）时，Bot 会作为容器内子进程自动运行：

1. 启动 DiceFrame 并在 **系统 → 插件 → 已安装** 中启用 `QQ / OneBot (NapCat · SnowCatQQ)`。
2. 在插件配置页填写连接参数（也可提前通过环境变量 `NAPCAT_HOST`、`NAPCAT_PORT`、`NAPCAT_TOKEN`、`NAPCAT_PROTOCOL`、`NAPCAT_CONNECTION_MODE`、`NAPCAT_WS_URL` 传入）：
   - **正向 WS（DiceFrame 主动连协议端）**：协议端在宿主机时，地址请填 `host.docker.internal` 或宿主机局域网 IP（**不要填 `127.0.0.1`**）。
   - **反向 WS（协议端主动连 DiceFrame）**：把插件监听地址设为 `0.0.0.0`，并在 `docker-compose.yml` 的 `ports:` 里把对应的反向 WS 端口映射出来。
3. 内置插件会自动生成内部 Bot API Token，无需手动填写；如果是外部 MaiBot Bridge，请在 **系统 → 设置 → 联机与集成 → Bot API 接入** 复制 Token。

### PC 原生版与 Docker 共用或隔离数据

原生运行默认读写项目内的 `./data`，Docker Compose 也挂载 `./data:/app/data`，两者可以直接共用同一份存档（切勿同时启动两个进程读写同一份 `data`）。如需彻底分开两套环境，把 Compose 里的卷改为 `./data-docker:/app/data` 即可。

---

## 常见问题排查（FAQ）

**1. 容器显示 Up，但浏览器打不开 `http://<服务器IP>:9876`？**
- 90% 是云服务器**安全组**或系统防火墙（`ufw` / `firewalld`）没放行 `9876`（原生部署为 `18000`）端口。先在云厂商控制台安全组放行 TCP 端口，再在机器上检查 `sudo ufw status`。

**2. 远程打开一直要密码，但我没设置过密码？**
- 只有在本机 `localhost` 直连首次打开时才会弹出自助设密；通过服务器或 NAS IP 远程访问时，请在服务器上执行 `cat ~/diceframe/data/access_token.txt` 读取初始口令，或者在环境变量里设置 `TRPG_ACCESS_TOKEN` 后重启。

**3. 运行 `docker compose pull` / `up` 报错 `no configuration file provided: not found`？**
- 你当前终端不在存放 `docker-compose.yml` 的目录里，先 `cd ~/diceframe` 再执行。如果当初是用 NAS 面板或 `docker run` 创建的容器，不能直接用 Compose 命令，请在原 NAS 面板或按原 `docker run` 参数重新拉取并重建容器。

**4. 容器里连不上宿主机跑的 Ollama、代理或 NapCat？**
- 在 Linux Docker 容器里，`127.0.0.1` 指的是**容器自己**而不是宿主机。请改填 `host.docker.internal`（确认 Compose 已配 `extra_hosts: ["host.docker.internal:host-gateway"]`）或宿主机真实局域网 IP，并确保宿主机对应服务监听在 `0.0.0.0` 而非仅 `127.0.0.1`。

**5. 套了 Nginx 之后，AI 回复一直转圈，过几十秒突然整段蹦出来？**
- Nginx 默认开启了响应缓冲，把 SSE 流式数据攒满才发给浏览器。在 `location /` 中加上 `proxy_buffering off;` 和 `proxy_cache off;` 并重载 Nginx 即可恢复逐字输出。

**6. 拉取 `ghcr.io/diceframe/diceframe:latest` 超时或失败？**
- 可把镜像地址换为 Docker Hub 镜像 `falconku/diceframe:latest`，或为 Docker 守护进程配置可用镜像加速源后重试。

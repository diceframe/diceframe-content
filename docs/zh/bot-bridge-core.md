# Bot Bridge 共享核心

中文 | [English](../en/bot-bridge-core.md)

Bot Bridge 用来把 DiceFrame 接到聊天平台。QQ（OneBot v11/v12）、Discord、Telegram、Slack 等适配器只处理各平台的消息收发与富展示，跑团逻辑、状态差分和实时同步统一交给共享底座。

核心代码位于 `src/bots/bridge_core/`；OneBot v11 / v12 通用传输驱动位于独立的 `src/bots/onebot/`。

## 它负责什么

平台无关的跑团与实时同步能力已内置在 `src/bots/bridge_core/`（并由 `src/bots/bridge_core/__init__.py` 统一导出）：

- **HTTP & SSE 客户端**（`client.py`）：调用 DiceFrame WebUI 的 REST 接口（绑定对局、角色认领、行动、自由掷骰、待掷检定、桌边发言、经济提案、属性加点、AI 托管、GM 指令、回滚等），并提供 `iter_game_sse` 订阅带 `Last-Event-ID` 断点续传的实时 SSE 事件流。
- **会话与玩家映射 store**（`store.py`）：把平台群/频道 + 用户映射到 DiceFrame `game_key` 与 player UID，维护 `binding_version` 绑定版本与变更监听，并持久化去重窗口与 SSE 游标。
- **检定可见性与快照选号**（`roll_selection.py` 的 `RollSelectionRegistry`）：统一强制私密检定（`visibility="private"`）仅限授权用户私聊查看与投掷、严禁泄露到群聊；并将 `待掷骰`/`checks` 列表序号绑定到快照中的具体 `request_id`，防止列表变化后误投另一条检定。
- **命令前缀与触发策略**（`triggers.py`）：识别前缀、裸命令与 `.r` 等骰子快捷命令。
- **通用命令解析**（`commands.py` + `command_lexicon.json`）：数据驱动的中英文跑团指令解析与路由。
- **语言解析**（`language.py`）：规范化对局语言，并在首次绑定前识别明确的中英文命令。
- **通用文本 presenter**（`presenters.py` + `src/localization/locales/bots/bridge_core/`）：把行动、检定、自由掷骰、桌边发言、前情、地图、支付等结果渲染为多语言文本，支持 `command_prefix` 参数。
- **通用业务调度**（`service.py` 的 `DiceFrameBridgeService`）：串起 client / store / commands / presenters / roll_selection，提供给所有平台适配器调用。
- **实时 SSE 调度器**（`sse_sync.py` 的 `BridgeSyncCoordinator`）：为每个已绑定聊天流维护独立 SSE 订阅、单飞防抖合并、指数退避重连、`event: revoked` 失效清理与轮询兜底（支持 `auto` / `sse` / `poll` 三种模式）；换绑或解绑时按 `binding_version` 立即取消旧连接与在途同步任务。
- **平台无关投影差分与 Push Sink**（`projection_sync.py` 的 `BridgeProjectionSyncer`、`BridgeSyncSink`、`BaseBridgeSyncSink`、`TextBridgeSyncSink`）：统一持有状态差分、多群独立游标、`run_id` 重开重置、每步异步前后 `binding_version` 防串流校验、断线多回合顺序补发与窗口遗漏提示（`on_rounds_missed`）、投递失败重试、失效绑定自动回收，以及隐私隔离（仅私聊付款人、过滤私密发言与私密检定）。

## 协议传输层与适配器职责

- **OneBot v11 / v12 通用传输（`src/bots/onebot/`）**：独立处理 OneBot v11（NapCat、Lagrange，含数组消息段和 CQ 码字符串）与 OneBot v12（SnowCatQQ 雪猫、SnowLuma，含 `send_message`、`mention`、`upload_file` + `base64://` 降级）的协议自动识别，以及**正向 WebSocket** 与**反向 WebSocket**（带 Bearer / `?access_token=` 鉴权）双模式。
- **各平台适配器（如 `plugins/qq-napcat`、未来的 Discord / Telegram 插件）**只需负责：
  - 读取平台事件、提取文本与用户/频道 ID，构造 `BridgeInput` 交给 `DiceFrameBridgeService`；
  - 实现 `BridgeSyncSink`（或直接复用 `TextBridgeSyncSink`）把 `BridgeProjectionSyncer` 推送的结构化事件渲染为平台原生样式（如 QQ 图片卡片、Discord Embed + 按钮、Telegram Markdown + Inline Keyboard）；
  - 处理平台配置、限速、插件进程生命周期与私聊引导。

HTTP 与 SSE 请求统一通过 `X-Bot-Token` 鉴权。DiceFrame 托管的插件由宿主生成并注入各自独立的内部 Token；只有完全独立运行的外部桥接才从 **系统 → 设置 → 联机与集成 → Bot API 接入** 复制全局 Token。连接测试调用 `/api/bot/ping`，同时验证地址与 Token，不依赖内置 QQ 插件是否启用。

## 语言与内置指令

Bot 绑定成功时，DiceFrame 会把当前对局语言一并返回并保存在聊天流绑定中。之后的帮助、状态、前情、地图、检定、发言、支付、建卡提示和错误信息都按该语言显示；旧绑定没有语言字段时继续使用中文。

共享核心与内置 QQ / OneBot 插件同时支持中文与英文指令：

- **入团与查询**：`绑定`/`bind`、`加入`/`join`（认领未认领或 AI 托管席位时自动交回真人控制）、`邀请`/`invite`、`新建角色`/`create character`、`AI车卡`/`AI character`、`状态`/`status`、`前情`/`recap`、`地图`/`map`、`感知`/`sense`、`加点`/`attributes`、`加 <属性> <数值>`/`add <attr> <n>`。
- **骰点与检定**：
  - 自由掷骰：`.r 1d20+2 感知`、`掷骰 2d6`、`roll 1d20+2 Perception`（同步写入对局记录）；
  - GM 发起的手动检定：`待掷骰`/`checks` 查看，`投检定 [序号]`/`rollcheck [n]` 完成（网页端发起公开检定时会通过 SSE 实时推送通知；私密检定仅允许对应授权玩家在私聊中查看与投掷，不会输出到群聊；编号绑定到列表快照，避免列表变动导致误投）；
  - 无参数 `掷骰`/`roll` 或 `投检定`/`rollcheck`：当且仅当当前频道恰有一条待你完成的可见手动检定时直接投出；有多条时列出带编号清单让你显式选择；无待掷检定时返回自动检定说明并提示自由掷骰语法；
  - 幸运选择：`幸运`/`luck`、`不用幸运`/`no luck`。
- **桌边发言与答疑（不消耗行动）**：`说 <台词>`/`say <text>`（角色内）、`场外 <内容>`/`ooc <text>`（场外）、`询问 <问题>`/`ask kp <question>`（桌外问主持人）。
- **经济与控场**：`支付`/`pay`、`确认支付 [序号]`/`confirm pay [n]`、`拒绝支付 [序号]`/`reject pay [n]`、`暂离`/`away`、`回来`/`back`、`推进`/`advance`、`托管 <角色名>`/`host <name>`、`取消托管 <角色名>`/`unhost <name>`、`gm <指令>`/`gm <directive>`、`回滚`/`rollback`。

## 触发策略

默认优先支持显式前缀：

- `跑团 ...`
- `/df ...`
- `/diceframe ...`

是否支持 `@机器人` 后的裸命令由适配器决定。若平台的 `@机器人` 会触发额外主回复或干扰正常聊天，必须默认 `prefix_only`；兼容旧用法时只能通过配置显式打开（例如 `mention_bare`），帮助文案仍优先引导用户使用前缀。

## 新平台接入（Discord / Telegram / Slack 等）

新平台适配器不需要重写跑团流程、状态差分、SSE 订阅、快照选号或隐私过滤，只需 3 步拼装共享 SDK：

1. **指令入口**：把平台消息转成 `BridgeInput(stream_id=..., platform_user_id=..., text=..., mentioned_bot=..., is_private=..., platform=...)`，交给 `DiceFrameBridgeService.handle(...)` 并发送 `BridgeResult.replies`。**务必如实传入 `is_private`**（群聊/频道为 `False`，私聊 DM 为 `True`），共享层会据此隔离私密检定与私密掷骰。
2. **实时推送**：直接使用 `TextBridgeSyncSink(send_stream_text=..., send_private_text=..., send_stream_image=..., api=client, asset_dir=...)` 快速跑通，或继承 `BaseBridgeSyncSink` 覆写 `on_round_advanced`、`on_rounds_missed`、`on_manual_roll_prompt`、`on_table_speech`、`on_private_payment_prompt`、`on_scene_image_changed` 等回调来渲染平台原生卡片或按钮。
3. **接线运行**：把 `BridgeProjectionSyncer(client, store, sink)` 交给 `BridgeSyncCoordinator(client, store, sync_stream=syncer.sync_stream, on_revoked=syncer.handle_revoked)`。`JsonBridgeStore` 在 `bind_group` / `unbind_group` 时会自动通知调度器按新 `binding_version` 取消旧流并切换订阅，无需公网回调即可获得毫秒级 SSE 推送与断线多回合补发。

### 海外常用平台自主适配参考（无需公网域名 / Webhook）

社区开发者可以基于 `src/bots/bridge_core/` 独立编写并打包为 `.dfplugin` 进程插件（详见 [插件开发指南](plugin-development.md)），进程由 DiceFrame 宿主启动并自动注入内部 `TRPG_BASE_URL` / `TRPG_BOT_TOKEN`（或 `DICEFRAME_BASE_URL` / `DICEFRAME_BOT_TOKEN`）与 `DICEFRAME_PLUGIN_DATA_DIR`：

#### Discord（Gateway v10 + REST API）

- **连接方式**：出站连接 `wss://gateway.discord.gg/?v=10&encoding=json`（心跳 + `RESUME` 断线重连），完全无需公网 IP 或反向代理。
- **权限与触发**：若使用文本前缀（`/df ...`），需在 Discord Developer Portal 开启 `MESSAGE_CONTENT` 意图；也可注册 `/df` Application Slash Command（交互回调转发为 `BridgeInput`）。
- **频道与私聊映射**：
  - 频道消息：`stream_id = str(channel_id)`，`is_private = False`；
  - 私聊 DM（`guild_id is None`）：通过 `store.bindings_for_platform(discord_user_id)` 反查玩家已认领的绑定频道 `stream_id`，并以 `is_private = True` 交给 `DiceFrameBridgeService` 处理私密检定与支付确认。
- **推荐 Sink 映射**：
  - `on_round_advanced` → Discord Embed（标题为回合号，正文为叙事）+ `quick_actions` 按钮（ActionRow）；
  - `on_rounds_missed` → 警告文本或黄色 Embed，附带 `/df recap` 提示；
  - `on_manual_roll_prompt` → Embed +「Roll」交互按钮（点击后执行 `rollcheck`）；
  - `on_scene_image_changed` → 调用 `client.download_scene_image(...)` 后以 `multipart/form-data` 上传附件图片；
  - `on_private_payment_prompt` → 通过 `POST /users/@me/channels` 打开与付款人的 DM 频道再发送私聊提示。

#### Telegram（Bot API 长轮询 `getUpdates`）

- **连接方式**：出站 HTTPS 长轮询 `GET https://api.telegram.org/bot<TOKEN>/getUpdates?timeout=30&offset=<next_id>`，家宽 NAT 后零配置可用，无需域名与 TLS 证书。
- **群组触发设置**：在 `@BotFather` 中关闭 Group Privacy（`/setprivacy` → `Disable`）以接收 `/df ...` 文本指令，或通过 `/setcommands` 注册 `/df` 斜杠命令。
- **频道与私聊映射**：
  - 群组/超级群：`stream_id = str(chat["id"])`（如支持话题群可拼接 `f"{chat_id}:{message_thread_id}"`），`is_private = False`；
  - 私聊（`chat["type"] == "private"`）：通过 `store.bindings_for_platform(str(from_user["id"]))` 找到对应已绑定群 `stream_id`，传入 `is_private = True`；
  - 注意 Telegram 规则：Bot 只能向主动发过 `/start` 的用户发起私聊，建议在 `加入`/`join` 成功提示中引导玩家点击一次 `https://t.me/<BotUsername>?start=dm`，确保私密检定与支付私聊可送达。
- **推荐 Sink 映射**：
  - `on_round_advanced` → `sendMessage`（Markdown/HTML）+ `reply_markup.inline_keyboard` 承载 `quick_actions`；
  - `on_rounds_missed` → `sendMessage` 发送遗漏回合提醒；
  - `on_manual_roll_prompt` → `sendMessage` + Inline Keyboard 掷骰按钮（收到 `callback_query` 后调用 `answerCallbackQuery` 并转发指令）；
  - `on_scene_image_changed` → `sendPhoto` 发送场景图；
  - `on_private_payment_prompt` → 向玩家私聊 `chat_id` 发送确认/拒绝 Inline Keyboard 按钮。

> [!TIP]
> 编写新适配器时可直接参考仓库内的无平台离线测试 [tests/test_bridge_projection_sync_multiplatform.py](https://github.com/diceframe/diceframe/blob/main/tests/test_bridge_projection_sync_multiplatform.py)，它用不到 30 行胶水代码就把 `DiceFrameBridgeService` + `TextBridgeSyncSink` + `BridgeProjectionSyncer` + `BridgeSyncCoordinator` 接成了可跑通实时 SSE、私聊支付、检定推送与桌边发言的最小适配器。

## 插件扩展

DiceFrame 的 `bot-extension` 进程插件可以在不修改 `bridge_core` 源码的情况下扩展聊天体验：

```text
平台消息
→ before_message（新增命令、修改或拦截消息）
→ 内置 Bridge / 游戏核心
→ after_result（修改展示结果）
→ render（替换文字、图片或卡片）
→ 平台发送
```

内置 QQ / OneBot 插件通过宿主注入的内部 Bot Token 调用扩展接口；MaiBot 插件会先从 `/api/bot/ping` 检测协议，支持时调用相同接口，不支持时保持旧逻辑。扩展失败、超时或没有处理时均回退内置展示。

插件输出可使用 `text`、`card` 和 `image`。动态图片必须写入插件专属运行目录，由 DiceFrame 验证路径、格式和 10 MB 大小限制后提供鉴权读取。详细协议和示例见 [插件开发指南](plugin-development.md#711-bot-bridge-扩展插件)。

扩展只控制聊天命令和展示。角色状态、骰点、余额、支付确认与存档修改仍由 DiceFrame 游戏核心决定。

## 当前进度

- **内置 QQ / OneBot 插件（`qq-napcat`）**：已接入 `src/bots/onebot/`（支持 OneBot v11/v12 自动识别、正向与反向 WS，兼容 NapCat、SnowCatQQ 雪猫、SnowLuma、Lagrange）与 `BridgeSyncCoordinator` + `BridgeProjectionSyncer` 实时 SSE 同步；图片卡片、私聊车卡向导保留在 QQ 适配层。
- **多平台同步底座**：`BridgeProjectionSyncer`、`BridgeSyncSink`、`TextBridgeSyncSink` 与 `BridgeSyncCoordinator` 已抽入 `bridge_core`，可供 Discord / Telegram 等新适配器直接复用。
- **离线全栈验证**：提供零真人 QQ 依赖的本地回环假 OneBot v11/v12 + 假 DiceFrame HTTP/SSE 自动化测试套件，覆盖正反向 WS、协议探测、图片上传降级、SSE 推送/断点续传/撤销与全量指令闭环。
- **插件管理与扩展**：**系统 → 插件 → 已安装** 支持 `.dfplugin` 安装、重扫与卸载（详见 [plugin-development.md](plugin-development.md)）；Bot Bridge 扩展支持 `before_message`、`after_result`、`render`。

# Shared Bot Bridge Core

[中文](../zh/bot-bridge-core.md) | English

Bot Bridge connects DiceFrame to chat platforms. Adapters for QQ (OneBot v11/v12), Discord, Telegram, Slack, and others handle only platform messaging and rich presentation, while DiceFrame's shared core owns tabletop command dispatch, state diffing, and real-time synchronization.

The platform-neutral core lives in `src/bots/bridge_core/`; the OneBot v11/v12 protocol driver lives separately in `src/bots/onebot/`.

## Responsibilities

Everything platform-neutral is built into `src/bots/bridge_core/` (exported from `src/bots/bridge_core/__init__.py`):

- **HTTP & SSE client** (`client.py`): calls DiceFrame REST endpoints (game binding, character claims, actions, free rolls, manual roll checks, table speech, economy proposals, attribute allocation, AI hosting, GM directives, rollback) and exposes `iter_game_sse` for live SSE streams with `Last-Event-ID` cursor resume.
- **Session and player mapping store** (`store.py`): persistently maps a platform chat stream and user to a DiceFrame `game_key` and player UID, plus dedup windows and SSE cursors.
- **Trigger policy** (`triggers.py`): recognizes prefixes, bare commands, and compact dice shorthands such as `.r`.
- **Shared command parsing** (`commands.py` + `command_lexicon.json`): data-driven bilingual command parsing and routing.
- **Language resolution** (`language.py`): normalizes the game language and recognizes explicit Chinese or English commands before binding.
- **Text presenters** (`presenters.py` + `src/localization/locales/bots/bridge_core/`): renders localized text for actions, checks, free rolls, table speech, recaps, maps, and payments with a configurable `command_prefix`.
- **Service orchestration** (`DiceFrameBridgeService` in `service.py`): coordinates the client, store, commands, and presenters for all adapters.
- **Real-time SSE coordinator** (`BridgeSyncCoordinator` in `sse_sync.py`): manages per-stream live SSE subscriptions, single-flight event coalescing, exponential backoff reconnects, `event: revoked` cleanup, and polling fallback (`auto` / `sse` / `poll` modes).
- **Platform-neutral projection differ & push sink** (`BridgeProjectionSyncer`, `BridgeSyncSink`, `BaseBridgeSyncSink`, `TextBridgeSyncSink` in `projection_sync.py`): owns state diffing, per-stream delivery cursors, `run_id` resets, in-flight rebind TOCTOU guards, retry-on-failure semantics, stale-binding eviction, and privacy scoping (payer-only payment DMs, public-only table speech and manual checks).

## Transport & Adapter Responsibilities

- **OneBot v11/v12 driver (`src/bots/onebot/`)**: isolates protocol auto-detection between OneBot v11 (NapCat, Lagrange—both array segments and CQ-code strings) and OneBot v12 (SnowCatQQ, SnowLuma—`send_message`, `mention`, `upload_file` with `base64://` fallback), over both **Forward WebSocket** and **Reverse WebSocket** (with Bearer / `?access_token=` auth).
- **Platform adapters (e.g. `plugins/qq-napcat`, or future Discord / Telegram plugins)** only:
  - Convert platform events into `BridgeInput` and pass them to `DiceFrameBridgeService`;
  - Implement `BridgeSyncSink` (or reuse `TextBridgeSyncSink` directly) to render pushed events into native UI (QQ PNG cards, Discord Embeds + Buttons, Telegram Markdown + Inline Keyboards);
  - Handle platform config, rate pacing, plugin process lifecycle, and platform-specific DM flows.

Both HTTP and SSE requests authenticate through `X-Bot-Token`. Managed plugins receive a host-generated internal token automatically; only standalone external bridges copy the global token from **System → Settings → Online & Integrations → Bot API**. `/api/bot/ping` verifies both URL and token independently from whether the built-in QQ plugin is enabled.

## Language & Built-in Commands

When binding succeeds, DiceFrame returns the game's language and the bridge stores it with the chat-stream binding. Help, status, recap, map, checks, speech, payment, character-creation, and error messages follow that language; legacy bindings without a language default to Chinese.

The shared core and built-in QQ / OneBot plugin accept both Chinese and English commands:

- **Joining & queries**: `bind`, `join` (automatically hands unclaimed/AI seats back to human control), `invite`, `create character`, `AI character`, `status`, `recap`, `map`, `sense`, `attributes`, `add <attr> <n>`.
- **Dice & checks**:
  - Free rolls: `.r 1d20+2 Perception`, `roll 2d6` (recorded on the table);
  - GM-requested manual checks: `checks` to list, `rollcheck [n]` to roll (pushed live via SSE when created in WebUI);
  - Bare `roll`: resolves your first pending manual check if one awaits you, otherwise explains automatic adjudication and shows quick-roll syntax;
  - Luck decisions: `luck` / `no luck`.
- **Table speech & Q&A (no action consumed)**: `say <text>` (in-character), `ooc <text>` (out-of-character), `ask kp <question>` / `ask: <question>` (out-of-character GM Q&A).
- **Economy & GM controls**: `pay`, `confirm pay [n]` / `reject pay [n]`, `away` / `back`, `advance`, `host <name>` / `unhost <name>`, `gm <directive>`, `rollback`.

## Trigger Policy

Explicit prefixes are supported by default:

- `跑团 ...`
- `/df ...`
- `/diceframe ...`

Each adapter decides whether a bare command after mentioning the bot is safe. Platforms where a mention may trigger another default reply should use `prefix_only`. Legacy bare-mention behavior should require an explicit option such as `mention_bare`, while help text continues to recommend prefixes.

## Adding Another Platform (Discord / Telegram / Slack)

A Discord, Telegram, or other adapter does not need to reimplement tabletop logic, state diffing, SSE subscriptions, or privacy filtering. Wire three shared building blocks:

1. **Command handling**: convert platform messages into `BridgeInput(stream_id=..., platform_user_id=..., text=..., mentioned_bot=...)`, call `DiceFrameBridgeService.handle(...)`, and send `BridgeResult.replies`.
2. **Real-time push rendering**: plug in `TextBridgeSyncSink(send_stream_text=..., send_private_text=...)` for instant text/image sync, or subclass `BaseBridgeSyncSink` and override `on_round_advanced`, `on_manual_roll_prompt`, `on_table_speech`, `on_private_payment_prompt`, or `on_scene_image_changed` to render native Discord Embeds/Buttons or Telegram Inline Keyboards.
3. **Sync lifecycle**: pass `BridgeProjectionSyncer(client, store, sink)` into `BridgeSyncCoordinator(client, store, sync_stream=syncer.sync_stream, on_revoked=syncer.handle_revoked)`, calling `coordinator.notify_bindings_changed()` on bind/unbind for live SSE push with automatic polling fallback.

## Plugin Extensions

DiceFrame `bot-extension` process plugins can extend chat behavior without modifying `bridge_core` source:

```text
platform message
→ before_message (add commands, change or intercept input)
→ built-in Bridge / game core
→ after_result (transform presentation data)
→ render (replace text, image, or card output)
→ platform delivery
```

The built-in QQ / OneBot plugin calls the extension route with its host-injected internal Bot token. The MaiBot plugin detects the protocol through `/api/bot/ping`, uses the same route when available, and keeps its legacy behavior otherwise. Failures, timeouts, and unhandled results fall back to built-in presentation.

Outputs may use `text`, `card`, or `image`. Dynamic images must be written under the plugin-specific runtime directory; DiceFrame validates the path, format, and 10 MB size limit before exposing an authenticated asset route. See the [plugin development guide](plugin-development.md#711-bot-bridge-extensions) for the protocol and example.

Extensions control chat commands and presentation only. Character state, rolls, balances, payment confirmation, and saved-game changes remain authoritative in DiceFrame's game core.

## Current Status

- **Built-in QQ / OneBot plugin (`qq-napcat`)**: powered by `src/bots/onebot/` (auto-detecting OneBot v11/v12 over Forward and Reverse WS for NapCat, SnowCatQQ, SnowLuma, and Lagrange) and real-time SSE sync via `BridgeSyncCoordinator` + `BridgeProjectionSyncer`; PNG cards and the DM AI character-draft wizard stay in the QQ adapter layer.
- **Multi-platform sync foundation**: `BridgeProjectionSyncer`, `BridgeSyncSink`, `TextBridgeSyncSink`, and `BridgeSyncCoordinator` live in `bridge_core` so Discord, Telegram, and future adapters reuse one authoritative sync core.
- **Offline full-stack verification**: loopback fake OneBot v11/v12 + fake DiceFrame HTTP/SSE test suites verify Forward/Reverse WS, protocol detection, image upload fallback, SSE push/cursor resume/revocation, and all gameplay commands with zero live QQ dependency.
- **Plugin management & extensions**: **System → Plugins → Installed** supports `.dfplugin` install, rescan, and uninstall ([plugin-development.md](plugin-development.md)); Bot Bridge extensions support `before_message`, `after_result`, and `render`.

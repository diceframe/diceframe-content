# DiceFrame User Guide

[中文](../zh/guide.md) | English

Whether you are a GM preparing a new adventure or a player joining the table, this is the place to start. The sections below cover everyday tasks—from creating a game, taking actions, and rolling dice to using chat bots and updating DiceFrame. For code and development details, see the relevant technical guides.

## First Launch

After starting DiceFrame, a prominent ready-URL banner is printed at the bottom of the terminal, and standalone desktop launches (Windows, macOS, or Linux with a desktop session) open your default browser automatically. The default address is:

```text
http://localhost:18000
```

> Launcher-managed runs, Docker, SSH, headless Linux, or runs with `--no-browser` / `TRPG_NO_BROWSER=1` skip automatic browser launch; open the address shown at the bottom of the console instead.

- **First-run password setup on localhost**: When opening a fresh instance from `http://localhost:18000` (or `127.0.0.1`) without `TRPG_ACCESS_TOKEN` set, the login page prompts you to set your own access password (or generate a strong one) directly in the browser—no need to hunt through console logs or files for an initial token.
- **Remote / server first access**: When connecting from a non-loopback address or through a reverse proxy, sign in with the generated token in `data/access_token.txt` or a preconfigured `TRPG_ACCESS_TOKEN`.

### AI providers and model routing (required, configure in the WebUI)

The model API powers adventure generation, check adjudication, and narration. **Configure it directly in the WebUI—no config files to edit:**

1. Open **System → Settings → Model API**, then pick a preset or enter a provider name, API format (OpenAI-compatible or Anthropic), Base URL, and API key under AI Providers.
2. Fetch the provider's model catalog or add supported model IDs manually with capability tags (chat / embedding / image / TTS / ASR).
3. Open **System → Settings → Model Routing** and assign a saved provider and model to the main role. Optionally assign a dedicated check-planner model, fallbacks, embedding, TTS, ASR, and image-generation roles.
4. Save from the bottom bar and use the connection-test buttons to verify each service.

Store each provider endpoint and credential once, then reuse it for the main model, fallbacks, embeddings, speech, and image generation. Current versions require saved providers and capability references. Old inline connection fields and AI environment variables are not activated or automatically converted: add providers and assign the roles manually after upgrading. A missing or deleted provider leaves its capability unconfigured; it does not revive old credentials. Browser/system voices and Edge TTS need no provider, and local providers may use an empty key.

### Long-term memory (vector memory) configuration (optional)

DiceFrame stores confirmed plot points as long-term memory and recalls them when generating new content. By default it uses keyword matching; enabling vector memory switches to semantic recall, which helps for long campaigns or information-heavy plots. Vector memory is **not required** — the game works fine without it.

Choose one of three sources:

**Option 1 (built-in local model, 3.3.0+, easiest):** no Ollama or any external inference program needed any more. In the Vector Memory card under **System → Settings → Model Routing**, pick the local model option and download it from the built-in catalog in one click (about 24 MB, optionally via the system proxy); it enables itself after inference verification. If the default host is unreachable, enter a **Custom model mirror / download URL (optional)** such as `https://hf-mirror.com`, your own mirror, or a GitHub Release base URL—every file is still verified against official SHA-256 hashes. Inference runs inside the DiceFrame process, nothing leaves your machine, and no provider key or extra service is required.

**Option 2 (older versions / advanced): Ollama and other external local services.** On versions before 3.3.0, or to use models outside the catalog (e.g. `bge-m3`), you can keep using [Ollama](https://ollama.com):

```powershell
ollama pull nomic-embed-text
```

Add a provider under **System → Settings → Model API** (or use the Ollama preset) with Base URL `http://127.0.0.1:11434`, an empty API key and model `nomic-embed-text`; select it in Vector Memory under **Model Routing**. Ollama listens on port `11434` by default and DiceFrame uses its native endpoint. You can also install `bge-m3` with `ollama pull bge-m3` and add it to the provider's model catalog. When DiceFrame runs in Docker, use `http://host.docker.internal:11434` (or a reachable host address), because `127.0.0.1` inside the container refers to the container itself; the built-in local model instead runs inside the container and needs no external address.

**Option 3: online service (alternative)**

For an online embedding service, save its endpoint and key in Model API and select its supported embedding model in Model Routing. For example, a SiliconFlow provider can use Base URL `https://api.siliconflow.cn/v1` and model `BAAI/bge-m3`, subject to that service's availability. This is a configuration example, not a partnership or sponsorship.

When you use an external service (Option 2 or 3), the Vector Memory card has these fields:

| Field | Description |
|-------|-------------|
| Provider | A saved provider from Model API; its address and key are edited there |
| Model | Embedding model name |
| Max input | `0` for automatic detection, or set per model |

Failures are logged and long-term memory falls back to keyword matching, so normal play is unaffected.

## Optional voice features

Text-to-speech and voice input are optional. See [Optional voice features](voice.md) for browser voices, online or local engines, voice mapping, voice input, and troubleshooting.

## Start a Game

Click **Create Adventure** from the top of the sidebar or **Overview**. The create page follows a **three-step wizard**, while the right-hand summary rail updates live and lets you launch whenever ready:

1. **World, rules & lore**: pick a world template, custom/AI-drafted world, adventure module, or restore from a seed; adjust the ruleset and lorebook mounting policy (world default with optional per-session exclusions, manual selection, or blank start).
2. **Party & seats**: choose solo or multiplayer, optionally protect the room with a password, and build seats by creating characters, reusing cards from the shared library or local vault, importing cards, or adding AI-controlled / unclaimed seats. Authoritative rulesets (such as D&D 2024) open the unified professional character builder (Quick Presets / Guided Steps / Expert View) with actionable validation messages that jump directly to the missing step.
3. **Preferences & launch**: set game language, difficulty, narrative perspective, story mode (prose or dialogue), GM tone, advancement mode, and header scene image, then review the summary rail and start **Play**.

Once in the game, submit an action such as “I inspect the runes on the wall.” DiceFrame sends it to the GM model, uses structured stage-1 tool calling for checks and world state mutations before streaming narration, and commits authoritative changes to HP, inventory, gold, experience, scenes, and quests.

### Choosing bundled rules

| Rules | Best for |
| --- | --- |
| D&D 5e Lite | Fast d20 free play with lightweight combat |
| 5E 2024 SRD advanced | D&D 2024 games that need the character center, authoritative combat, spell slots and class resources |
| CoC 7e Lite | d100 investigation horror with Push and skill growth |
| CoC 7e Advanced Investigation (from the 5.1 preview) | Tracks daily sanity loss, bouts of madness and investigator development. Existing Lite saves keep their rules |
| Free d20 / custom rules | Check and combat extensions declared by a content pack or custom ruleset |
| Gal narrative | Dialogue / visual-novel style play |

Rule names and translations are display-only and never change mechanics. See [Rules and dice](https://github.com/diceframe/diceframe/blob/main/docs/en/rules-and-dice.md) for adjudication and combat extensions.

## Find your way around

DiceFrame ships with the V3 responsive desktop/mobile interface by default. The collapsible left sidebar is organized into three groups, while the top bar offers the `Ctrl/Cmd+K` command palette, quick table switcher, **World Chronicles**, announcements, device QR pairing, language switcher, and appearance drawer:

| Sidebar group | Pages | Everyday tasks |
| --- | --- | --- |
| Play | **Overview**, **Play** | Resume recent saves, launch the top **Create Adventure** wizard, and run active tabletop sessions. |
| Content | **Character Management**, **Lorebook**, **Library**, **Content Packs**, **Rules & Gameplay**, **Creator Studio** | Manage shared character cards and party sheets, browse worlds and lorebooks, install content packs, and author/package projects. |
| System | **Memory Vault**, **Dialogue Archive**, **Plugins**, **Settings** | Search long-term memory, inspect turn/processing logs, manage runtime plugins, and configure application settings. |

Under **System → Settings**, configuration is organized into **4 groups / 10 flat sections** with sidebar search, a floating save/discard bar for unsaved edits, and a leave-confirmation prompt so changes are never silently lost.

| Settings group | Sections and coverage |
| --- | --- |
| Models & AI | **Model API** stores providers and credentials (with built-in presets for DeepSeek, OpenAI, Anthropic, SiliconFlow, Zhipu AI, and Ollama); **Model Routing** assigns main, check-planner, fallback, embedding, TTS, ASR, and image models alongside folded advanced generation & reasoning effort controls. |
| General | **Gameplay & Assistant** sets new-game defaults and DF Agent budgets; **Voice & Narration** configures TTS voices, voice profiles, offline Kokoro, and ASR recording tests; **Appearance & Language** sets light/dark mode, built-in skins, plugin themes, backgrounds, and UI language. |
| Network & Security | **Network & Mirrors** manages proxy and GitHub/plugin mirror speed tests; **Online & Integrations** handles share URL, standalone CORS allowlist, Bot API, and tunnel status; **Security & Privacy** handles access password, HTTPS/TLS, device QR pairing, DiceFrame Hub & privacy, and login history. |
| System | **Honors** lights and manages community badges; **About & Maintenance** provides version updates, rollback, restart, test timeout, runtime log export/cleanup, **Frontend UI Bundle (Hot Update)**, and the temporary fallback link to the frozen legacy V2 interface (`/legacy/`). |

> **Upgrading from the legacy V2 interface**: `/` now defaults to the V3 interface, with a one-time welcome/upgrade notice on first visit. If a workflow hits an unexpected blocker, open **System → Settings → About & Maintenance → Frontend UI Bundle (Hot Update)** and select **Temporarily switch back to Legacy UI (V2)** (`/legacy/`, frozen compatibility snapshot that receives no new features).

For exact configuration behavior, see [AI and interface settings](https://github.com/diceframe/diceframe/blob/main/docs/en/ai-settings.md). These instructions follow the current main branch; older releases may have different menus.

## Content library and adventures

Use **Content → Content library** to find worlds, lorebooks and adventures. A world supplies the setting, default rules and associated books; lorebooks provide detailed NPC, place and background references. Each lorebook card shows its own title and separately identifies bound worlds. Search and the content-language filter narrow the cards; **World lore** follows the selected world/game scope.

The library toolbar also opens the world gallery, adventure workbench, script import and source management. The gallery previews or clones a world into an editable personal copy; the adventure workbench creates, AI-drafts or organizes adventures. For projects that combine many assets, use **Content → Workshop**.

For ready-made content, open **Content → Content packages**, preview the installation, resolve blocking messages and confirm. Check the completion or error status, then choose an installed adventure to start a game. A pack can contain adventures and reusable resources; it is not limited to D&D. The selected adventure and installed rules runtime must be compatible, and prose imports do not add executable rules.

To bring your own material, open **Import script** from the library toolbar:

1. Import UTF-8 Markdown/TXT, a text-layer PDF, Foundry Adventure export JSON, or unencrypted Fantasy Grounds XML/`.mod`. Scanned PDFs need OCR first.
2. Review extracted scenes, chapters, references and GM notes. Imported material starts GM-only; choose what to make public.
3. Correct validation errors or explicitly retain unsupported references as prose. The publication checklist explains why **Publish as adventure** is unavailable.
4. Validate and publish, then use the adventure to create a game.

Optional AI organization sends the draft to the configured main model and consumes tokens. Confirm the notice first; progress and Cancel are available. Completed calls may still be billed after cancellation. Review and adopt the result before publishing. The import does not execute external module scripts. See [Content, characters and play](https://github.com/diceframe/diceframe/blob/main/docs/en/content-and-play.md) for authoring and compatibility details.

## Languages and Content

Interface language changes WebUI text. Game language is stored in the save and controls GM narration, opening scenes, summaries, quick actions, and AI-generated content.

World templates, lorebooks, and content packs have their own `language`. Create prioritizes matching content but still shows other languages. Selecting Chinese content in an English UI does not translate the content, and vice versa.

Starting with 3.3.0, backend messages returned to clients (errors, action results) are localized to the request language as well: the WebUI and mobile clients follow the interface language; bots, scripts and third-party callers without a language header still receive Simplified Chinese, exactly as before. This is the first batch (`src/webui` scope); messages from other modules remain Chinese for now.

Content V2 rules use one canonical core `<rule_id>.json` with typed overlays at
`locales/<locale>/<rule_id>.json`. Overlays may change display fields but never mechanics. Legacy
`<rule_id>_en.json`/`<rule_id>_ja.json` files are V1 compatibility inputs only and must not be used
for new content.

## The Play Page

The Play page runs as an immersive full-screen tabletop (the global sidebar collapses automatically). The top bar shows the current scene, round, and quick controls, while the dockable/resizable sidebar (left or right) provides four tabs: **Character**, **Party**, **Scene**, and **Host Workbench** (host only). On phones, bottom drawers give quick access to character, scene, party, and host controls.

- **Action input**: describe the action in natural language. When skills are available, optionally select a skill near the composer; otherwise the system decides automatically. Toggle action suggestions or use voice input right beside the composer.
- **Character & Full Dossier**: the Character tab displays HP, AC, initiative, ability scores (with an English/localized abbreviation toggle), and quick gear. Click **Open Full Dossier** to inspect and manage **Overview & Stats / Build & Equipment (including attunement requirements) / Spellbook / Rest & Level Up / Persona & Background** in a modal without leaving the table.
- **Party & Table Talk**: member cards show acted, awaiting roll, or away status alongside worn community badges, and support **Table Talk** out-of-character bubbles. Hosts can invite friends, copy takeover links, edit seats, mark Away/return, toggle AI control, or remove members.
- **Host Workbench** (host only): groups core table controls (Advance, force progression, encounters, party rest), check & narration tools (manual checks with advantage/disadvantage sources and passive checks, surprise initiative, scene image generation), room/multiplayer controls, and quick references—plus a **Deep Workbench** modal for rules, scenes, saves, and world settings.
- **Scene panel & 2D Tactical Combat**: includes Locations, Tactical Boards, and Scene Gallery. Authoritative combat rulesets (such as D&D 2024) enable **2D Grid Combat** by default during encounter prep, featuring line-of-sight **2D Fog of War** (unexplored / explored / currently visible; translucent overview for the GM, line-of-sight obscured for players) and a live combat bar with action economy, combat transcript lines (ally chatter and GM beat narration), and immunity/resistance/vulnerability badges.
- **Combat communication**: during authoritative combat you can talk in the combat channel without triggering checks, spending actions, or advancing the round; mechanical actions still use the combat bar or tactical grid.
- **World Chronicles**: open **World Chronicles** from the top bar for a campaign timeline, discovered locations, and known character relationships.

## Characters and the Card Vault

**Content → Character Management** provides tabs for **Shared Character Library**, **Current Game**, and **Local Card Vault**, with grid/list views, rule filters, search, sorting, D&D 5e import, AI character generation, and quick portrait switching:

- **Multiplayer sharing & batch actions**: host-created cards default to private; toggle **Share for multiplayer** on individual cards or use **Batch Select** to bulk-share/unshare (plugin cards are shared automatically). Shared cards appear directly in the player Join page selector.
- **Lossless export & import**: batch export saves a single card as `.json` or multiple cards as a `.zip` bundle (preserving portable portraits, authoritative build data, and UTF-8 filenames). Import supports `.json`, Tavern/SillyTavern `.png` cards (with optional embedded lorebook or NPC import), and lossless round-trip `.zip` bundles exported by DiceFrame.
- **Unified authoritative builder & dossier**: rules with professional sheets (such as D&D 2024) reuse the same authoritative builder across Create, Character Management, and Join. In-game narrative persona edits, server-authoritative short/long rests, leveling, and attunement live inside the **Full Character Dossier**.
- **Local card vault & player passport**: the **local card vault** lives only in the current browser; you can export it or bring a card to a seat without uploading it. A **player passport** (`dfp_...`) claims your own character when you change devices or rejoin on the same server. It is not vault sync and cannot move cards between servers.

## Tactical Scenes

Tactical scenes are this game's grid battle maps, opened from **Scenes → Tactical boards** on the Play page.

- **View**: zoom, pan and reset the view, and toggle grid, lights, walls, labels and measuring. Hex grids are display-only and are not executed.
- **Quick Battle**: automatically places the party and encounter tokens and activates the scene.
- **Edit** (host only): create scenes, upload backgrounds, place tokens, walls and lights, and adjust grid, darkness, layers and object properties. Unsaved changes can be discarded; if the scene changed elsewhere, reload or explicitly overwrite it.
- **Bind actors**: a token must be bound to a player, enemy or companion before it can join grid combat. Unimported Foundry actors show only the token's own data; attributes are never guessed.
- **Import**: accepts Foundry VTT scene JSON (v14 primary, v13 best-effort) and portable scene definitions from content packs or adventures. Preview the conversion report, then create, update, duplicate or skip each item; scripts and macros are never executed. Only the host can import or edit.
- A scene imported from FVTT JSON alone may have no background: create one from the game's map background, upload a background in the editor, or ask DF Agent for a top-down battlemap.

## Scene Images and Generation

After configuring an OpenAI-compatible image model under **System → Settings → Model Routing**, you can generate the current scene image manually on the Play page, or enable automatic scene generation so major scene changes render in the background. Generation uses only public narration and never sends character-private information.

View this game's images under **Scene → Scene gallery**; the host can also replace the current scene image manually. A failed generation never affects play or saves.

## Memory and Logs

**System → Memory Vault** lists this game's long-term memory; search it, correct an entry, or forget one. Without an embedding model it still uses keyword and structured retrieval.

**System → Dialogue Archive** shows the game log, dialogue log and processing log for reviewing actions, checks and generation. Export and clear runtime logs under **System → Settings → About & Maintenance → Runtime logs**.

## Turns and Actions

Solo games progress after one action is submitted.

In multiplayer, each active player may submit one action per round. DiceFrame advances when every active player has submitted, or when the GM manually forces progression. There is no timeout: a slow or disconnected player remains in the waiting list until the GM decides. A player may revise the current action within the configured limit; only the final version is sent to the GM model.

## Multiplayer

The GM creates a game and uses **Invite friends** from the Party panel or Host Workbench to copy an invitation URL (if the save is currently solo, generating an invite can convert it to multiplayer upon confirmation). Players open that URL directly without extracting or typing room identifiers:

- **One-click rejoin**: returning on the same browser shows a **Previously joined this room** card at the top of the Join page to jump straight back to your seat.
- **Create or pick a card**: create a character (authoritative rulesets launch the full professional builder) or select a card from the combined **Shared Library + Local Vault** picker.
- **Claim or take over a seat**: claim an unclaimed seat, or paste a GM-issued takeover link beneath the party preview when switching devices.
- **Play together**: submit actions, open the Full Character Dossier, chat in Table Talk, and interact with tactical boards from your own player view.

The GM opens member controls for takeover links, editing, Away/return, AI control, or removal. A **Takeover link** resumes an existing character; **Invite friends** invites newcomers. Ordinary players never see host-only management actions. Marking a temporarily absent player Away stops them from blocking the round until they return.

## External Access

Players outside your LAN need a tunnel, virtual LAN, or router port forwarding. DiceFrame has no partnership with the third-party services below; choose one based on price, network and privacy policy.

Point the tool at the local WebUI address:

```text
Windows portable or source: http://127.0.0.1:18000
Default Docker deployment: http://127.0.0.1:9876
```

If the tunnel runs on another device or container, replace `127.0.0.1` with the DiceFrame host's LAN address, container name, or Docker gateway.

- **SakuraFrp**: use a TCP tunnel with local IP `127.0.0.1` and local port `18000`. Their guide requires a non-mainland node for HTTP over TCP; enable HTTPS or a free subdomain before sharing.
- **Cloudflare Tunnel**: point the Public Hostname at `http://127.0.0.1:18000` (or `9876` for Docker). It suits a stable HTTPS hostname and does not require a public IP.
- **Cloudflare Quick Tunnel plugin**: install it from **System → Plugins → Market**, enable it, and use **System → Plugins → Tools** for one-click setup (tunnel status also appears under **System → Settings → Online & Integrations**). The `trycloudflare.com` address changes on every start and is intended for short sessions; set an access password first under **System → Settings → Security & Privacy**.
- **Tailscale Funnel**: exposes the local port on `*.ts.net` without a domain. It is beta with bandwidth/port limits, and reachability varies by network.
- **Public IP without a domain**: use an ACME client that supports IP certificates plus a local reverse proxy. IP certificates last 160 hours and require automatic renewal.

Whichever method you use, copy the external HTTPS address into **System → Settings → Online & Integrations → Share link address**. DiceFrame never replaces it automatically. Before sharing, set an access password under **System → Settings → Security & Privacy**, prefer HTTPS, expose only the WebUI port, and close the tunnel after the game. Basic rate limiting is not a substitute for a DDoS service.

## Dice Flow

Some actions resolve directly; others require a check. Players describe actions naturally and never need to type “check” or click a roll button. After the action batch closes, a separate GM adjudication phase reads every action and calls `dice_checks` with existing players, attributes/skills, and targets. The server rolls exactly once and the narration phase must follow that fixed result:

1. A player submits an action.
2. A solo action advances immediately; multiplayer advances when everyone acts or the GM forces it.
3. The adjudication phase decides which actions warrant checks.
4. The server rolls once and shows reveal cards in action order.
5. The GM narrates from those immutable results.

New games reveal dice automatically by default. The GM can change this under **Host Workbench → Deep Workbench → Rules**; an existing save keeps its recorded choice. CoC failures that can spend Luck still pause for the owning player or GM to decide. That decision never rerolls the die. For rulesets such as D&D 2024, the Host Workbench manual-roll panel also supports selecting ability/skill, advantage/disadvantage sources, and passive checks.

**System → Settings → Gameplay & Assistant** sets defaults for new games, including dice reveal, supported Push behavior, action suggestions and narration preferences. Changing defaults does not rewrite existing saves. The GM adjusts a running game's preferences in the Host Workbench.

When available, the skill selector sits near the action composer. A successful submission resets it to automatic judgment; a failed draft keeps the selection for retry. Each player can toggle action suggestions on their device without losing free-form input.

## DF Agent

The owner's DF Agent can inspect current state, search bundled help and prepare changes. Review and confirm proposed writes in the application. It uses the main model and may consume tokens; ordinary player pages do not expose it.

On phones, fold the task workspace to leave room for conversation. **System → Settings → Gameplay & Assistant** controls DF Agent visibility, restores a misplaced launcher, and sets its output budget (default 4096 tokens per model request). This is not a total task cost cap; generation tools keep their own budgets.

## Reading State Changes

After GM narration, the State changes panel shows what was actually committed to the save:

- HP damage or healing.
- Items gained, lost, or consumed.
- Gold gained, paid, or deducted.
- Experience and level changes.
- Scene or situation changes.
- Character-private perceptions.

If prose and recorded state conflict, the recorded state is authoritative.

### Confirming a Purchase

When the story offers something that costs money, DiceFrame asks the paying player to confirm first. No money is deducted and no item is added before confirmation.

In multiplayer, the player who is paying confirms the purchase. The purchase completes only when that character has enough money; rejecting it or having insufficient funds leaves both the balance and inventory unchanged.

## Chat Bot

DiceFrame can connect a Web game to QQ group chat through the built-in `QQ / OneBot (NapCat · SnowCatQQ)` plugin (plugin ID `qq-napcat`), supporting **OneBot v11** (NapCat, Lagrange) and **OneBot v12** (SnowCatQQ, SnowLuma) over both **Forward WebSocket** and **Reverse WebSocket**, with **real-time SSE sync** and automatic polling fallback. The adapter uses HTTP and SSE APIs and does not read saves directly.

1. Open `QQ / OneBot (NapCat · SnowCatQQ)` under **System → Plugins → Installed**.
2. Configure the protocol (recommended: **Auto-detect** for both v11 and v12), WebSocket mode (Forward WS or Reverse WS), host, port, and `access_token` (or enter a full Forward WS URL such as `ws://127.0.0.1:3001/onebot/v12`).
3. Enable the plugin and save (click **Restart** after changing connection settings).
4. Copy the one-time Bot binding command from the game page.
5. Send it to the target group to link the chat and start real-time SSE sync.

The built-in plugin receives its DiceFrame Bot API Token automatically. For an external bridge such as MaiBot, copy the DiceFrame URL and token from **System → Settings → Online & Integrations → Bot API** into that bridge. Regenerating the token invalidates the old value.

The Bot follows the current game's language for help, status, recap, map, checks, table speech, payment, character-creation, and error messages. The examples below use the English commands; Chinese games retain the corresponding Chinese commands.

## Plugins and Market

If your Content Pack Market offers **Community stores**, you can subscribe to catalogs shared by their operators. To publish static packs yourself, see [How to open a community store](community-store.md).

V3 separates data-only content packs (**Content → Content Packs**) from runtime extensions (**System → Plugins**, with tabs for Installed, Market, Content Pack Browser, Themes & Skins, Plugin Tools, and UI Extensions). Open **System → Plugins → Market** to browse community plugins. The Market is an index: authors retain their source repositories while DiceFrame pins the latest stable Release to an exact commit during installation.

- Both Content Packs and the Plugin Market support search, categories, download/rating stats, and atomic multi-package group installation—a mid-flight failure or power loss rolls the whole group back, and every install leaves an auditable receipt used for crash recovery.
- Adventure packs that need an extra rules runtime are labeled "requires runtime X ≥N" on their detail page; import previews and install prompts explain what is missing until the runtime is installed.

- Supported means the integration exists now. Partial means only the listed subset works. Reserved types cannot be installed from the store.
- Source pinned means installation resolves the latest stable GitHub Release to an exact commit and checks the plugin ID, version, and permissions again. It is not a code-safety guarantee.

The Market prefers DiceFrame Hub for catalog metadata, review state, aggregate statistics, likes, ratings, and a sanitized README. If Hub is offline, DiceFrame uses its disk cache or the public registry mirrors, and local play remains available. Plugin packages are still downloaded directly from the author's repository; Hub does not proxy package bodies. Browsing the public catalog creates no installation identity. A local token is created only when an install event, like, or rating needs one. First start requires active acceptance of the Terms and acknowledgment of the Privacy Policy. Anonymous usage statistics are separate and off by default; heartbeats begin only after active opt-in and confirmation. The choice can be disabled or cleared in the DiceFrame Hub and privacy section under **System → Settings → Security & Privacy**. Heartbeats contain only the DiceFrame version, coarse operating system, and time bucket—not games, characters, plugin lists, model settings, logs, or game content.
- `official`, `verified`, and `community` describe source/review level, not absolute safety. Install process plugins only from trusted authors.
- A disabled Install button is accompanied by a reason. Bundled plugins update with DiceFrame; entries without a public repository or stable Release cannot be installed.
- After installation, review permissions under Installed, enter the plugin's own settings, and enable it. QQ/NapCat still needs no manually entered DiceFrame Bot Token.
- The Market checks for plugin updates and notifies users; installing or updating requires manual confirmation. Process plugins only notify and require confirmation; permission or runtime expansion also requires confirmation.
- Privately shared plugins should use a `.dfplugin` file produced by the packaging script. Select **Install Local Package** in the **System → Plugins** header. After manually copying a plugin directory, click **Rescan**.
- Chat presentation extensions may add commands or replace status, map, and other replies with custom text, images, or cards. If an extension fails, DiceFrame keeps using its built-in presentation; the extension cannot rewrite authoritative character state, rolls, or payment results.

## Themes and Appearance

Display mode, built-in skins, effects, and background images live under **System → Settings → Appearance & Language** (and the top-bar appearance drawer). Plugin themes must be installed first.

1. Open **System → Plugins → Market**, install a theme plugin, then enable it under Installed.
2. Select the enabled theme under **System → Plugins → Themes & Skins** or **System → Settings → Appearance & Language**. The selection is stored only in the current browser; reset to return to a built-in theme.
3. Custom background images (for both the main app and login screen) stay in the current browser and are never uploaded or included in plugin packages.

Since 4.0.0 the Market accepts v3 full-style themes. These can replace application styles and declare a limited set of overview copy and region layout changes; installing, enabling and updating always require your confirmation. Even when permissions are unchanged, v3 themes only notify about updates and never replace the active theme automatically. If styling fails to load, DiceFrame falls back to a built-in theme. If a theme makes the interface hard to use, open `#/overview?df_theme=safe` to start without plugin themes.

## Creator Studio

In DiceFrame 5.1.2, an **adventure** is a work you can start a game with, and a **content pack** is an installable `.dfplugin` file. A pack can include one or more adventures or bundle resources such as worlds, lorebooks, rules, and character cards on their own. You can make an adventure locally and package it when you are ready to share.

### Make your first adventure

1. Open **Content → Library → Adventures** and click **New Adventure**. In **Overview**, name it “The Bridgekeeper’s Letter” and enter the description “After the storm, the bridgekeeper has left a letter. Visit the bridge tower and find out what it says.” Saving creates a local adventure with a starting scene.
2. Click **Start Adventure** on its card. Choose a compatible ruleset, world, and character in the game setup, then check for the starting scene in the adventure panel. You can start a game from your local adventure here.
3. To edit the opening and branches on a scene canvas, open **Content → Creator Studio**, create an **Adventure** project such as “A Letter at the Bridge,” then click **Open Studio**. In **Story & Flow**, open the adventure graph and select its opening node. Set the description to “An unsent letter lies on the table in the bridge tower. The envelope reads ‘Find the bridgekeeper on the north bank before high tide.’” Keep the node as the start, save, and click **Validate**.
4. After validation, click **Playtest**. In 5.1.2, this builds and installs the current project locally, then tries to start a game with a quick character preset. If the ruleset has no preset, open the installed adventure from the library and use the game setup to choose a character and start. Check the opening and clue in the test game. Use your project's own pack ID to avoid colliding with a pack already installed.

### Package an adventure or resources for sharing

- **Share one adventure with another author.** Use **Download** in its card's overflow menu to export a `.dfadventure.zip`. The recipient can add it to their own library through **Import Adventure** on the Adventures page.
- **Share a Creator Studio project.** Choose **Build Package** in the project toolbar's overflow menu to download a `.dfplugin`.
- **Bundle existing works.** Return to the Creator Studio home page and click **Export content pack**. Give the pack a name and ID, select “The Bridgekeeper’s Letter” and any worlds, lorebooks or character cards to share with it, then choose **.dfplugin package**. To share resources such as a lorebook on their own, select the resources. Include the matching world if an adventure requires a fixed world.
- **Check the recipient's workflow.** Import the `.dfplugin` under **Content → Content Packs** in another DiceFrame 5.1.2 instance. Preview the installation impact, install, and enable the pack if needed. If the pack contains an adventure, select “The Bridgekeeper’s Letter” in its details to start a game. For a resource pack, use the matching world, lorebook, or character page.

To work directly with files, copy the [playable Lantern Harbor example](https://github.com/diceframe/diceframe/blob/v5.1.2/plugins/examples/starter-adventure/README.md). See the [Content Pack V2 format](content-pack-format-v2.md) for resource paths, translations and manifest fields, and [Plugin Registry and Review](plugin-registry.md) for submission requirements.

## Local Embedding Models (Optional)

Semantic recall for long-term memory needs an embedding model. Besides remote OpenAI-compatible endpoints, 3.3.0 lets you install models from the built-in catalog under **System → Settings → Model Routing** (about 24 MB, via system proxy or an optional custom mirror / GitHub Release base URL, always verified by official SHA-256). Local models run inference on your machine; text never leaves it. With this you no longer need Ollama or other external inference programs — that was the local setup for older versions and remains an advanced option.

- Vectors from different models never mix: switching models rebuilds the index in the background, and semantic recall temporarily falls back to keyword recall.
- A corrupted or deleted model no longer breaks startup: the embedding capability pauses with a clear notice and recovers once fixed or reinstalled.
- Installing and rebuilding models are owner actions that require owner confirmation.

## Common Chat Commands

The examples below use `@bot` for mentioning the Bot:

```text
@bot help
@bot join CharacterName
@bot create character
@bot AI character
@bot invite
@bot recap
@bot map
@bot status
@bot attributes
@bot add STR 1
@bot sense
@bot .r 1d20+2 Perception
@bot checks
@bot rollcheck
@bot say Hold on, I hear footsteps behind the door
@bot ooc Give me two minutes
@bot ask kp is there anything unusual in this room?
@bot luck
@bot no luck
@bot pay
@bot confirm pay
@bot reject pay
@bot I inspect the runes on the wall
@bot advance
@bot host CharacterName
@bot unhost CharacterName
@bot gm give 5 hp to Erin
@bot rollback
@bot away
@bot back
```

- `join CharacterName`: bind the platform account to a Web character (automatically switches unclaimed/AI seats to human control).
- `create character`: get character-creation instructions or an entry link.
- `AI character`: generate a character draft for confirmation.
- `invite`: send the player join link.
- `recap`: show the public recap and recent turns.
- `map`: show the current and known locations.
- `status` / `attributes` / `add <attr> <n>`: show the claimed character summary or spend level-up attribute points.
- `sense`: request character-private information, normally by direct message.
- `.r <expr> [reason]` / `roll <expr>`: perform a free dice roll recorded on the table. Sending bare `roll` resolves your first pending manual check if one awaits you, or explains automatic adjudication.
- `checks` / `rollcheck [n]`: view or roll GM-requested manual checks (pushed live via SSE when created in WebUI).
- `say <text>` / `ooc <text>`: in-character or out-of-character table speech without consuming an action, synced with WebUI.
- `ask kp <question>`: ask the GM out of character without acting. It uses only public story, rules, and what this character knows; it does not submit an action, advance the story, trigger a check, or consume this round's action.
- `luck` / `no luck`: spend Luck for a regular success or keep a failed check.
- `pay`: view pending economy proposals; use `confirm pay [n]` or `reject pay [n]` to decide.
- `advance`: let the GM or an authorized account advance.
- `host <name>` / `unhost <name>`: hand a seat to server AI hosting or back to its human player (GM / authorized users).
- `gm <directive>` / `rollback`: run a GM resource/revive/narrative directive or roll back the last round (GM / authorized users).
- `away` / `back`: leave temporarily or resume participation.

## Chat Actions

Players may mention the Bot and send a natural-language action:

```text
@bot I circle behind the guard and look for the key on his belt
```

Chat and Web use the same adjudication and full-table/manual progression flow. When a check is needed, the server rolls automatically and the Bot sends a compact line such as `🎲 Character · Strength Check d20=… vs DC … → Success`, followed by GM narration and recorded state changes.

For standalone dice rolls outside action adjudication, use `@bot .r 1d20+2 Perception` (or `@bot roll 2d6`), or `@bot rollcheck` when the GM posts a manual roll request. Sending bare `@bot roll` resolves your first pending manual check if one exists, otherwise it explains the automatic check flow.

## Private Information

Some clues belong to one character, such as hidden doors, hallucinations, dreams, private thoughts, or unique perceptions. In group chat, send:

```text
@bot sense
```

The Bot attempts a direct message. If that fails, it asks the player to check temporary-session or friend settings.

## Honors Hall

**System → Settings → Honors** lights community commemorative badges. Redeem an event code on the website first to obtain a claim code starting with `DFB1.`, then paste it here. The claim code is this device's identity: paste it on a new device to restore the display, with no account required.

- The cabinet shows owned badges with issue dates; set a featured badge and optionally wear it on the Play page.
- One plaque is shown per device at a time. Pasting another plaque's claim code switches the display, and the old code can be pasted back at any time. To combine badges onto one plaque, select Merge when redeeming on the website.
- The community honors wall shows event winners and community contributors; without a connection it shows this device's records only.
- Remove clears only the current device's display; paste the claim code again to restore it.

## Mobile and Standalone Frontend

Open the same server address in a mobile browser to join a game. Party, character and GM controls move into drawers. You can also [download the stable Android APK](https://github.com/diceframe/diceframe-android/releases/latest) to host a game on your phone or connect to a remote server. The app requires Android 8.0 or later on a 64-bit ARM device (`arm64-v8a`).

If the frontend is deployed separately to Cloudflare Pages or another static host, see [Standalone WebUI](standalone-webui.md) for the backend address, CORS allowlist and HTTPS setup.

## Updating DiceFrame

Check for application updates and **Frontend UI Bundle (Hot Update)** under **System → Settings → About & Maintenance**. The apply method depends on the installation:

- **Frontend UI hot updates**: signed UI bundles can download and apply silently in the background without restarting the backend, and can be rolled back to the bundled version at any time.
- Windows portable builds can download and apply an update in the WebUI. A failed candidate returns to the old version.
- Extracted source releases can apply an update and then ask for a manual restart.
- Git development checkouts should use `git pull`.
- Managed Docker installations with a compatible Python/system runtime can apply ordinary application updates from **System → Settings → About & Maintenance**. Failed candidate validation returns to the previous program and its readable data.
- Legacy Docker images and base-runtime changes require pulling an image and recreating the container with its existing data mount, ports and environment. In the original Compose directory, use `docker compose pull` followed by `docker compose up -d`. Keep a `docker run` deployment's original options when recreating it.

Back up the complete `data/` directory, including updater-managed data and binding records. `latest` follows stable releases; preview images require their explicit version tag. Initial migration to managed updates may require one image replacement. See [Application Updates](https://github.com/diceframe/diceframe/blob/main/docs/en/updates.md) for the installation-specific steps, retained datasets and rollback behavior.

## Troubleshooting

### The AI does not respond

Check **System → Settings → Model API** and **Model Routing**, then run Test connection. Common causes are an incorrect API key, model name, incompatible base URL, or network failure.

### Update check returns HTTP 403

The anonymous request quota used for version checking is temporarily exhausted. Only update notifications are affected; games, saves, and model calls continue to work. Retry later or open the project's Releases page directly.

### A player cannot act

The character may be dead, not joined to the game, waiting during resolution, or viewed through GM preview. Check player status before refreshing.

### The Bot does not respond

Confirm that the `QQ / OneBot` plugin is enabled, then verify the WebSocket mode (Forward vs Reverse WS), protocol (recommended: `auto`), host/port (or full `ws_url`/path), and `access_token` match your NapCat / SnowCatQQ / SnowLuma setup. The group must also be bound to a game.

### Group chat does not progress

A multiplayer round may still be waiting for another active player. The GM can send `@bot 推进` or force progression in the WebUI.

### State looks wrong

Refresh the game detail. If narration conflicts with State changes, the recorded changes are authoritative. Preserve the save instead of deleting `data/` if further investigation is needed.

### Will upgrades delete custom worlds or rules?

No. Bundled templates are synchronized into `data/templates/`, while custom and AI-generated content is kept as user data. Upgrades refresh built-ins without overwriting user content. Copy the complete `data/` directory when moving computers.

If `data/config.json` or `data/secrets.json` is damaged, DiceFrame preserves it as `*.corrupt-timestamp.json` and starts with a safe empty configuration. Do not publish the preserved copy because it may contain API keys or credentials.

### Can I publish saves or chat logs?

This is not recommended. `data/` may contain API keys, access credentials, real group IDs, private messages, and complete campaign records. Never commit `data/`, `.env`, logs, or caches to a public repository.

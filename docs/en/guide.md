# DiceFrame User Guide

[中文](../zh/guide.md) | English

Whether you are a GM preparing a new adventure or a player joining the table, this is the place to start. The sections below cover everyday tasks—from creating a game, taking actions, and rolling dice to using chat bots and updating DiceFrame. For code and development details, see the relevant technical guides.

## Find your way around

| Navigation | Everyday tasks |
| --- | --- |
| Overview | Create an adventure or resume a save. |
| Play | Enter the current game, describe actions, and view the party, scenes and GM workspace. |
| Characters | Manage this game's characters and NPCs, the shared card library and the character center. |
| Content | World lore, Content library, Workshop, Content packages and Rules. |
| Manage | Memory, Logs, Extension Hub and Settings. |

Content and Manage are groups; the pages above open from them. In **Manage → Settings**, search sits at the top of the sidebar and opens the matching field. On phones, the category list can fold beneath it.

| Settings group | Where to go |
| --- | --- |
| Models and AI | **Model API** saves providers and credentials; **Model Routing** assigns models and contains the folded Advanced generation settings. |
| Connection and integrations | Network Proxy, Share Address, Bot API; Backend Connection appears in the standalone frontend. |
| Security and privacy | Access Password and Security, including DiceFrame Hub and privacy. |
| General | **General** combines interface language, speech, DF Agent and maintenance. **Game** stores new-game defaults. **Appearance** changes themes/backgrounds. **Honors Hall** lights community badges. **About** contains updates and restart controls. These are five separate pages in the same group, not children of General. |

For exact configuration behavior, see [AI and interface settings](https://github.com/diceframe/diceframe/blob/main/docs/en/ai-settings.md). These instructions follow the current main branch; older releases may have different menus.

## First Launch

Start the WebUI and open the address printed in the terminal, normally:

```text
http://localhost:18000
```

### AI providers and model routing (required, configure in the WebUI)

The model API powers adventure generation, check adjudication, and narration. **Configure it directly in the WebUI—no config files to edit:**

1. Open **Manage → Settings → Model API**, then add the provider name, API format (OpenAI-compatible or Anthropic), Base URL, and API key under AI Providers.
2. Fetch the provider's model catalog or add supported model IDs manually.
3. Open **Manage → Settings → Model Routing** and assign a saved provider and model to the main role. Add two fallbacks or assign embedding, TTS, ASR, and image-generation roles when needed.
4. Save and use the relevant connection-test buttons to verify each service.

Store each provider endpoint and credential once, then reuse it for the main model, fallbacks, embeddings, speech, and image generation. Current versions require saved providers and capability references. Old inline connection fields and AI environment variables are not activated or automatically converted: add providers and assign the roles manually after upgrading. A missing or deleted provider leaves its capability unconfigured; it does not revive old credentials. Browser/system voices and Edge TTS need no provider, and local providers may use an empty key.

### Long-term memory (vector memory) configuration (optional)

DiceFrame stores confirmed plot points as long-term memory and recalls them when generating new content. By default it uses keyword matching; enabling vector memory switches to semantic recall, which helps for long campaigns or information-heavy plots. Vector memory is **not required** — the game works fine without it.

Choose one of three sources:

**Option 1 (built-in local model, 3.3.0+, easiest):** no Ollama or any external inference program needed any more. In the Vector Memory card under **Manage → Settings → Model Routing**, pick the local model option and download it from the built-in catalog in one click (about 24 MB, from Hugging Face or its mirror, optionally via the system proxy); it enables itself after the download is verified. Inference runs inside the DiceFrame process, nothing leaves your machine, and no provider key or extra service is required.

**Option 2 (older versions / advanced): Ollama and other external local services.** On versions before 3.3.0, or to use models outside the catalog (e.g. `bge-m3`), you can keep using [Ollama](https://ollama.com):

```powershell
ollama pull nomic-embed-text
```

Add a provider under **Manage → Settings → Model API** with Base URL `http://127.0.0.1:11434`, an empty API key and model `nomic-embed-text`; select it in Vector Memory under **Model Routing**. Ollama listens on port `11434` by default and DiceFrame uses its native endpoint. You can also install `bge-m3` with `ollama pull bge-m3` and add it to the provider's model catalog. When DiceFrame runs in Docker, use `http://host.docker.internal:11434` (or a reachable host address), because `127.0.0.1` inside the container refers to the container itself; the built-in local model instead runs inside the container and needs no external address.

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

Open **Overview** and select **Create Adventure**. The create page has four steps, and the summary on the right updates as you choose:

1. **Play mode and world**: choose Free adventure (the GM drives the story) or Adventure module (prepared plot and scenes from a content package). For a module, choose the content package source and adventure package. The world can come from a template, your own description, or an AI draft; language, seed and extra background are under Language, seed, and extra background. Adjust the rules on this page if needed.
2. **Game settings**: choose solo or multiplayer, difficulty, narrative perspective, story mode (prose or dialogue), GM style, and any progression mode the rules support.
3. **Party and seats**: create characters, reuse cards from the shared library, import character cards, or set up AI-controlled and unclaimed seats. Rules with professional sheets open the character center for creation.
4. **Confirm**: review the world, rules, books, characters and settings, then enter Play.

Once in the game, submit an action such as “I inspect the runes on the wall.” DiceFrame sends it to the GM model, parses narrative state tags, and records changes to HP, inventory, gold, experience, scene, and related state.

### Choosing bundled rules

| Rules | Best for |
| --- | --- |
| D&D 5e Lite | Fast d20 free play with lightweight combat |
| 5E 2024 SRD advanced | D&D 2024 games that need the character center, authoritative combat, spell slots and class resources |
| CoC 7e Lite | d100 investigation horror with Push and skill growth |
| Free d20 / custom rules | Check and combat extensions declared by a content pack or custom ruleset |
| Gal narrative | Dialogue / visual-novel style play |

Rule names and translations are display-only and never change mechanics. See [Rules and dice](https://github.com/diceframe/diceframe/blob/main/docs/en/rules-and-dice.md) for adjudication and combat extensions.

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

The top of the Play page shows the current scene, round and progression state; the party and (for the host) the GM workspace sit on the right, with narration and scenes in the center. On phones, Game tools opens the character, scene and party drawers.

- **Action input**: describe the action in natural language. When skills are available, you can optionally pick this action's skill inside the input frame; otherwise the system decides automatically. Suggestions beside the title only change the buttons on this device.
- **Party**: member cards mark acted, awaiting a roll, or away. The host uses **⋯ Member actions** for control links, editing, Away/return, AI control and removal; **Invite friends** is at the bottom of the member list.
- **GM workspace** (host only): grouped into Party, Rules & settings, and Needs attention. Use **Advance** after all active players act, or force progression when the table needs it; pending checks, economy decisions and AI-seat issues appear under Needs attention.
- **Scene panel**: contains Locations, Tactical boards and Scene gallery. Locations show known place relationships; tactical boards are covered below; the gallery holds scene images generated for this game, and the host can replace the current image manually.
- **Combat communication**: during authoritative combat you can talk in the combat channel without triggering checks, spending actions or advancing the round; mechanical actions still use the combat tools.
- **Mobile**: party, character and GM controls move into drawers; the Character status edge button reopens a closed character panel.

## Characters and the Card Vault

The Characters page has this game's characters, this game's NPCs, and the shared character card library. Current-game characters can edit their profile, level up, rest, and be saved to the shared library or local vault. The shared library supports search, sorting, DiceFrame cards, Tavern/SillyTavern cards, and D&D 5e characters.

Rules with professional sheets (such as D&D 2024) open the character center with Basic information, Profile, Build & growth, Rest & recovery, and Spells for spellcasting classes. Profile fields are narrative data that never recalculate abilities, equipment, HP or spells; build fields are read-only, and leveling goes through class advancement. Short and long rests roll Hit Dice on the server and settle spell slots and class resources.

The **local card vault** lives only in the current browser; you can export it or bring a card to a seat without uploading it. A **player passport** (`dfp_...`) claims your own character when you change devices or rejoin on the same server. It is not vault sync and cannot move cards between servers.

## Tactical Scenes

Tactical scenes are this game's grid battle maps, opened from **Scenes → Tactical boards** on the Play page.

- **View**: zoom, pan and reset the view, and toggle grid, lights, walls, labels and measuring. Hex grids are display-only and are not executed.
- **Quick Battle**: automatically places the party and encounter tokens and activates the scene.
- **Edit** (host only): create scenes, upload backgrounds, place tokens, walls and lights, and adjust grid, darkness, layers and object properties. Unsaved changes can be discarded; if the scene changed elsewhere, reload or explicitly overwrite it.
- **Bind actors**: a token must be bound to a player, enemy or companion before it can join grid combat. Unimported Foundry actors show only the token's own data; attributes are never guessed.
- **Import**: accepts Foundry VTT scene JSON (v14 primary, v13 best-effort) and portable scene definitions from content packs or adventures. Preview the conversion report, then create, update, duplicate or skip each item; scripts and macros are never executed. Only the host can import or edit.
- A scene imported from FVTT JSON alone may have no background: create one from the game's map background, upload a background in the editor, or ask DF Agent for a top-down battlemap.

## Scene Images and Generation

After configuring an OpenAI-compatible image model under **Settings → Model Routing**, you can generate the current scene image manually on the Play page, or enable automatic scene generation so major scene changes render in the background. Generation uses only public narration and never sends character-private information.

View this game's images under **Scenes → Scene gallery**; the host can also replace the current scene image manually. A failed generation never affects play or saves.

## Memory and Logs

**Manage → Memory** lists this game's long-term memory; search it, correct an entry, or forget one. Without an embedding model it still uses keyword and structured retrieval.

**Manage → Logs** shows the game log, dialogue log and processing log for reviewing actions, checks and generation. Export and clear runtime logs under **Settings → General → Maintenance → Runtime logs**.

## Turns and Actions

Solo games progress after one action is submitted.

In multiplayer, each active player may submit one action per round. DiceFrame advances when every active player has submitted, or when the GM manually forces progression. There is no timeout: a slow or disconnected player remains in the waiting list until the GM decides. A player may revise the current action within the configured limit; only the final version is sent to the GM model.

## Multiplayer

The GM creates a game and uses **Invite friends** beneath the party member list to copy an invitation URL. Players open that URL directly; they do not extract or type a room/host identifier. Players can:

- Join the current game.
- Create a character.
- Claim an existing character.
- Submit actions from their own player page.

The GM opens **⋯ Member actions** at the right of a member card for a control link, editing, Away/return, AI control or removal, as permitted by that member's state. A **Control link** resumes an existing character; **Invite friends** invites newcomers. These owner controls are not shown to ordinary players. Mark a temporarily absent player Away so they stop blocking the round; restore them when they return.

**Party actions** sits between the member list and Rules recap. Rules that support rest expose party-rest controls there; the GM can request rolls, while players can resume pending rolls or view their roll history. On phones, open **Game tools → Party**. The left-edge Character status button reopens a closed character panel.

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
- **Cloudflare Quick Tunnel plugin**: install it from **Extension Hub → Market**, enable it, and use its Tools tab for one-click setup. The `trycloudflare.com` address changes on every start and is intended for short sessions; set an access password first.
- **Tailscale Funnel**: exposes the local port on `*.ts.net` without a domain. It is beta with bandwidth/port limits, and reachability varies by network.
- **Public IP without a domain**: use an ACME client that supports IP certificates plus a local reverse proxy. IP certificates last 160 hours and require automatic renewal.

Whichever method you use, copy the external HTTPS address into **Manage → Settings → Share Address → Share link address**. DiceFrame never replaces it automatically. Before sharing, set an access password, prefer HTTPS, expose only the WebUI port, and close the tunnel after the game. Basic rate limiting is not a substitute for a DDoS service.

## Dice Flow

Some actions resolve directly; others require a check. Players describe actions naturally and never need to type “check” or click a roll button. After the action batch closes, a separate GM adjudication phase reads every action and calls `dice_checks` with existing players, attributes/skills, and targets. The server rolls exactly once and the narration phase must follow that fixed result:

1. A player submits an action.
2. A solo action advances immediately; multiplayer advances when everyone acts or the GM forces it.
3. The adjudication phase decides which actions warrant checks.
4. The server rolls once and shows reveal cards in action order.
5. The GM narrates from those immutable results.

New games reveal dice automatically by default. The GM can change this under **GM workspace → Rules → Check flow → Dice reveal**; an existing save keeps its recorded choice. CoC failures that can spend Luck still pause for the owning player or GM to decide. That decision never rerolls the die.

**Manage → Settings → Game**, directly below General, sets defaults for new games, including dice reveal, supported Push behavior, action suggestions and narration preferences. Changing defaults does not rewrite existing saves. The GM adjusts a running game's preferences in its workspace.

When available, the skill selector sits above the action button inside the input frame. A successful submission resets it to automatic judgment; a failed draft keeps the selection for retry. Each player can use **Suggestions** beside the action panel title to hide or show suggestions on their device without losing free-form input.

## DF Agent

The owner's DF Agent can inspect current state, search bundled help and prepare changes. Review and confirm proposed writes in the application. It uses the main model and may consume tokens; ordinary player pages do not expose it.

On phones, fold the task workspace to leave room for conversation. **Manage → Settings → General → DF Agent** controls its visibility, restores a misplaced launcher and sets its output budget (default 4096 tokens per model request). This is not a total task cost cap; generation tools keep their own budgets.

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

DiceFrame can connect a Web game to QQ group chat through the built-in QQ/NapCat plugin. The adapter uses HTTP APIs and does not read saves directly.

1. Open QQ / NapCat under **Manage → Extension Hub → Installed**.
2. Enter the NapCat WebSocket address, port, and token.
3. Enable QQ / NapCat.
4. Copy the Bot binding command from the game page.
5. Send it to the target group.

The built-in plugin receives its DiceFrame Bot API Token automatically. For an external bridge such as MaiBot, copy the DiceFrame URL and token from **Manage → Settings → Bot API** into that bridge. Regenerating the token invalidates the old value.

The Bot follows the current game's language for help, status, recap, map, payment, character-creation, and error messages. The examples below use the English commands; Chinese games retain the corresponding Chinese commands.

## Extension Hub and Market

**Manage → Extension Hub** groups installed plugins, Market, content resources, Themes, Tools and declarative UI into one page. Open **Extension Hub → Market** to browse community plugins. The Market is an index: authors retain their source repositories while DiceFrame pins the latest stable Release to an exact commit during installation.

- Since 3.3.0 plugins and content live in the unified **extension center**: the module library supports search, categories and a featured shelf; multiple packages can be installed as one atomic group — a mid-flight failure or power loss rolls the whole group back, and every install leaves an auditable receipt used for crash recovery.
- Adventure packs that need an extra rules runtime are labeled "requires runtime X ≥N" on their detail page; import previews and install prompts explain what is missing until the runtime is installed.

- Supported means the integration exists now. Partial means only the listed subset works. Reserved types cannot be installed from the store.
- Source pinned means installation resolves the latest stable GitHub Release to an exact commit and checks the plugin ID, version, and permissions again. It is not a code-safety guarantee.

The Market prefers DiceFrame Hub for catalog metadata, review state, aggregate statistics, likes, ratings, and a sanitized README. If Hub is offline, DiceFrame uses its disk cache or the public registry mirrors, and local play remains available. Plugin packages are still downloaded directly from the author's repository; Hub does not proxy package bodies. Browsing the public catalog creates no installation identity. A local token is created only when an install event, like, or rating needs one. First start requires active acceptance of the Terms and acknowledgment of the Privacy Policy. Anonymous usage statistics are separate and off by default; heartbeats begin only after active opt-in and confirmation. The choice can be disabled or cleared in the DiceFrame Hub and privacy section under **Manage → Settings → Security**. Heartbeats contain only the DiceFrame version, coarse operating system, and time bucket—not games, characters, plugin lists, model settings, logs, or game content.
- `official`, `verified`, and `community` describe source/review level, not absolute safety. Install process plugins only from trusted authors.
- A disabled Install button is accompanied by a reason. Bundled plugins update with DiceFrame; entries without a public repository or stable Release cannot be installed.
- After installation, review permissions under Installed, enter the plugin's own settings, and enable it. QQ/NapCat still needs no manually entered DiceFrame Bot Token.
- The Market checks for plugin updates and notifies users; installing or updating requires manual confirmation. Process plugins only notify and require confirmation; permission or runtime expansion also requires confirmation.
- Privately shared plugins should use a `.dfplugin` file produced by the packaging script. Select it under Local Install. After manually copying a plugin directory, use Rescan Local Plugins.
- Chat presentation extensions may add commands or replace status, map, and other replies with custom text, images, or cards. If an extension fails, DiceFrame keeps using its built-in presentation; the extension cannot rewrite authoritative character state, rolls, or payment results.

## Themes and Appearance

Display mode, built-in palettes and background images live under **Manage → Settings → Appearance**. Plugin themes must be installed first.

1. Open **Manage → Extension Hub → Market**, install a theme plugin, then enable it under Installed.
2. Open **Manage → Extension Hub → Themes** and select an enabled theme under Plugin themes. The selection is stored only in the current browser; use Clear to return to a built-in theme.
3. Custom background images stay in the current browser and are never uploaded or included in plugin packages.

Since 4.0.0 the Market accepts v3 full-style themes. These can replace application styles and declare a limited set of overview copy and region layout changes; installing, enabling and updating always require your confirmation. Even when permissions are unchanged, v3 themes only notify about updates and never replace the active theme automatically. If styling fails to load, DiceFrame falls back to a built-in theme. If a theme makes the interface hard to use, open `#/overview?df_theme=safe` to start without plugin themes.

## Creator Studio

**Content → Workshop** opens the creator studio: organize templates, world books, rules, books, characters and media as projects with revisions, validation, preview, build, playtest and submission receipts. The floating AI assistant edits projects with you in a streaming conversation; confirm items one by one or turn on auto-approve. Builds are validated before submission; you can playtest directly in the workbench, export a content package, or register it in the online content packages submission flow under **Content → Content packages**.

## Local Embedding Models (Optional)

Semantic recall for long-term memory needs an embedding model. Besides remote OpenAI-compatible endpoints, 3.3.0 lets you install models from the built-in catalog under **Manage → Settings → Model Routing** (about 24 MB, downloaded from Hugging Face or its mirror, optionally via the system proxy). Local models run inference on your machine; text never leaves it. With this you no longer need Ollama or other external inference programs — that was the local setup for older versions and remains an advanced option.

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
@bot sense
@bot ask kp is there anything unusual in this room?
@bot pay
@bot confirm pay
@bot reject pay
@bot I inspect the runes on the wall
@bot advance
@bot away
@bot back
```

- `join CharacterName`: bind the platform account to a Web character.
- `create character`: get character-creation instructions or an entry link.
- `AI character`: generate a character draft for confirmation.
- `invite`: send the player join link.
- `recap`: show the public recap and recent turns.
- `map`: show the current and known locations.
- `status`: show the claimed character summary.
- `sense`: request character-private information, normally by direct message.
- `ask kp <question>`: ask the GM out of character without acting. It uses only public story, rules, and what this character knows; it does not submit an action, advance the story, trigger a check, or consume this round's action.
- `pay`: view pending payments; use `confirm pay` or `reject pay` to decide.
- `advance`: let the GM or an authorized account advance.
- `away` / `back`: leave temporarily or resume participation.

## Chat Actions

Players may mention the Bot and send a natural-language action:

```text
@bot I circle behind the guard and look for the key on his belt
```

Chat and Web use the same adjudication and full-table/manual progression flow. When a check is needed, the server rolls automatically and the Bot sends a compact line such as `🎲 Character · Strength Check d20=… vs DC … → Success`, followed by GM narration and recorded state changes.

The compatibility command `roll` only explains this automatic flow; it never rolls again or confirms a pending die.

## Private Information

Some clues belong to one character, such as hidden doors, hallucinations, dreams, private thoughts, or unique perceptions. In group chat, send:

```text
@bot sense
```

The Bot attempts a direct message. If that fails, it asks the player to check temporary-session or friend settings.

## Honors Hall

**Manage → Settings → Honors Hall** lights community commemorative badges. Redeem an event code on the website first to obtain a claim code starting with `DFB1.`, then paste it here. The claim code is this device's identity: paste it on a new device to restore the display, with no account required.

- The cabinet shows owned badges with issue dates; set a featured badge and optionally wear it on the Play page.
- One plaque is shown per device at a time. Pasting another plaque's claim code switches the display, and the old code can be pasted back at any time. To combine badges onto one plaque, select Merge when redeeming on the website.
- The community honors wall shows event winners and community contributors; without a connection it shows this device's records only.
- Remove clears only the current device's display; paste the claim code again to restore it.

## Mobile and Standalone Frontend

Browsers and phones use the same address; the phone layout moves party, character and GM controls into drawers. DiceFrame also offers an Android client, with installers on [diceframe-mobile Releases](https://github.com/diceframe/diceframe-mobile/releases).

If the frontend is deployed separately to Cloudflare Pages or another static host, see [Standalone WebUI](standalone-webui.md) for the backend address, CORS allowlist and HTTPS setup.

## Updating DiceFrame

Check for a new version in the Version Update section under **Manage → Settings → About**. The apply method depends on the installation:

- Windows portable builds can download and apply an update in the WebUI. A failed candidate returns to the old version.
- Extracted source releases can apply an update and then ask for a manual restart.
- Git development checkouts should use `git pull`.
- Managed Docker installations with a compatible Python/system runtime can apply application updates from **Manage → Settings → About**. Failed candidate validation returns to the previous program and its readable data.
- Legacy Docker images and base-runtime changes require pulling an image and recreating the container with its existing data mount, ports and environment. In the original Compose directory, use `docker compose pull` followed by `docker compose up -d`. Keep a `docker run` deployment's original options when recreating it.

Back up the complete `data/` directory, including updater-managed data and binding records. `latest` follows stable releases; preview images require their explicit version tag. Initial migration to managed updates may require one image replacement. See [Application Updates](https://github.com/diceframe/diceframe/blob/main/docs/en/updates.md) for the installation-specific steps, retained datasets and rollback behavior.

## Troubleshooting

### The AI does not respond

Check model settings and Test connection. Common causes are an incorrect API key, model name, incompatible base URL, or network failure.

### Update check returns HTTP 403

The anonymous request quota used for version checking is temporarily exhausted. Only update notifications are affected; games, saves, and model calls continue to work. Retry later or open the project's Releases page directly.

### A player cannot act

The character may be dead, not joined to the game, waiting during resolution, or viewed through GM preview. Check player status before refreshing.

### The Bot does not respond

Confirm that QQ/NapCat is enabled, then check the NapCat WebSocket host, port, and token. The group must also be bound to a game.

### Group chat does not progress

A multiplayer round may still be waiting for another active player. The GM can send `@bot 推进` or force progression in the WebUI.

### State looks wrong

Refresh the game detail. If narration conflicts with State changes, the recorded changes are authoritative. Preserve the save instead of deleting `data/` if further investigation is needed.

### Will upgrades delete custom worlds or rules?

No. Bundled templates are synchronized into `data/templates/`, while custom and AI-generated content is kept as user data. Upgrades refresh built-ins without overwriting user content. Copy the complete `data/` directory when moving computers.

If `data/config.json` or `data/secrets.json` is damaged, DiceFrame preserves it as `*.corrupt-timestamp.json` and starts with a safe empty configuration. Do not publish the preserved copy because it may contain API keys or credentials.

### Can I publish saves or chat logs?

This is not recommended. `data/` may contain API keys, access credentials, real group IDs, private messages, and complete campaign records. Never commit `data/`, `.env`, logs, or caches to a public repository.

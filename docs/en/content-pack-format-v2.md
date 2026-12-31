# Content Pack V2 Format, Localization, and Migration

[中文](../zh/content-pack-format-v2.md) | English

To make a playable adventure or package existing works in the app, see the [authoring and packaging tutorial](guide.md#make-your-first-adventure). Use this page to author or inspect the manifest, resources, and translations inside a `.dfplugin`.

## Manifest and Resource Identity

The manifest uses independent version fields:

```json
{"schema_version":1,"content_schema_version":2,"locale_schema_version":1,"default_locale":"en"}
```

`schema_version` is the plugin manifest version, `content_schema_version` is the content resource model
(1 or 2), and `locale_schema_version` is the locale overlay format version (currently 1).
`default_locale` sets the pack's default language. The host rejects unknown future versions. Resource identity is the `(owner, kind,
local_id)` tuple represented by `ResourceRef`, for example `core:item:longsword` or
`plugin:my-pack:item:moon_blade`. Canonical IDs include `fighter`, `longsword`, `chain_mail`,
`athletics`, and `str`; `longsword` may be displayed as `长剑`, `Longsword`, or `ロングソード`,
while keeping its ID of `longsword`. The same `kind` and `local_id` must be unique within an owner.
Different owners can reuse a local ID.

Use `contributes` in `plugin.json` to register resource paths. Store core resources under `content/` and
locale overlays under `locales/<locale>/`, mirroring the path under `content/`, such as
`items/moon_blade.json`. The host still supports `content_schema_version: 1`. Use
`content_schema_version: 2` for new packs.

## Localization Rules

Content V2 separates resource identity from display language. Every resource has a stable canonical
`id`; language data lives in a `locales/<locale>/` overlay. An overlay may change names, descriptions,
labels, prompts, and other display fields, but never dice systems, numeric values, capabilities,
permissions, default rules, or other deterministic mechanics.

- The host tries the requested language tag, its base language, `en` for non-Chinese requests, the pack's `default_locale`, and its base language, in that order. The host applies its language policy first, such as mapping a paused language to `en`.
- For a `ja-JP` request with neither a `ja-JP` nor a `ja` overlay, the host uses an available `en` overlay before checking the pack's default, even when the default is `de`.
- The host selects one overlay per resource. Missing fields come from the core file. If no overlay matches, the host uses the core file as-is.
- Do not use `name_en`, `name_ja`, or a translated name as a resource identity.
- `damage_dice`, `ac_base`, and other mechanics belong only in core; putting them in locale is rejected.
- Rules and worlds use plain IDs and reject duplicate IDs across plugins. Ordinary items, classes, spells, NPCs, and character templates coexist through namespaced `ResourceRef` values.

## Copyable Item Example

```text
my-pack/plugin.json
my-pack/config.schema.json
my-pack/content/items/moon_blade.json
my-pack/locales/en/items/moon_blade.json
```

`plugin.json` registers the item file and declares the pack's default and supported languages.

```json
{
  "id": "my-pack",
  "name": "Moon Pack",
  "version": "0.1.0",
  "plugin_type": "content-pack",
  "schema_version": 1,
  "content_schema_version": 2,
  "locale_schema_version": 1,
  "default_locale": "en",
  "supported_locales": ["en"],
  "contributes": {"items": ["content/items/moon_blade.json"]}
}
```

`config.schema.json` declares the pack's enable switch.

```json
{"type":"object","properties":{"enabled":{"type":"boolean","default":false,"ui":{"control":"switch"}}}}
```

`content/items/moon_blade.json` defines the item's ID and damage dice.

```json
{"id":"moon_blade","type":"weapon","damage_dice":"1d8"}
```

`locales/en/items/moon_blade.json` provides its name and description.

```json
{"locale_schema_version":1,"locale":"en","target":{"kind":"item","id":"moon_blade"},"fields":{"name":"Moon Blade","description":"A blade that catches moonlight."}}
```

Run these commands from the DiceFrame repository root, replacing `my-pack` with the path to the pack directory.
Both validation commands should report `"ok": true`.

```bash
python scripts/validate_content_module.py my-pack --json
python scripts/package_plugin.py my-pack
python scripts/validate_content_module.py dist/plugins/my-pack-0.1.0.dfplugin --json
```

Under **Content → Content Packs**, import the generated `.dfplugin`. Preview the installation impact, then install and enable the pack.

## World Locale Example

To add a world to the same pack, add `"world_templates": ["content/worlds/moon_vale.json"]` to
`contributes` in `plugin.json`. Define the world and its starter lore entry in `content/worlds/moon_vale.json`.

```json
{
  "world_id": "moon_vale",
  "world_name": "月谷",
  "default_rule": "base_d20",
  "suggested_difficulty": "standard",
  "starter_lorebook": [
    {"id": "npc_guide", "type": "npc", "tier": "core", "name": "向导", "content": "熟悉月谷的向导。"}
  ]
}
```

`locales/en/worlds/moon_vale.json` identifies the world in `target`, translates its display fields in
`fields`, and translates the existing starter lore entry by its `npc_guide` ID.

```json
{
  "locale_schema_version": 1,
  "locale": "en",
  "target": {"kind": "world", "id": "moon_vale"},
  "fields": {"world_name": "Moon Vale"},
  "starter_lorebook": {
    "npc_guide": {"name": "Guide", "keywords": ["guide"], "content": "A guide who knows Moon Vale."}
  }
}
```

`fields` can also provide `description`, `world_setting`, and `starter_scene`. The core file defines the starter
lore entry list, entry IDs, `type`, `tier`, `default_rule`, and `suggested_difficulty`.

## Authoring and Packaging in DiceFrame 5.1

- Use `declared_contributions` for custom content types (`content`), declarative views (`views`), sandboxed mechanics (`mechanics`), and definition patches (`definition_patch`). Use `contributes` to register conventional resource paths. Sandboxed mechanics require `mechanics.execute` and a separate enable confirmation. The built-in runtime that executes sandboxed mechanics in 5.1 is `core:dnd2024`. [Extension guide](https://github.com/diceframe/diceframe/blob/main/docs/plugins/EXTENDING_EN.md#declare-a-capability)
- Use `min_app_version` for the minimum application version, `requires.rulesets` for runtime dependencies, and `kind_schema_versions` for record format versions. Check the target release and index validator before submitting. For example, the 5.1 host accepts `definition_patch` and `requires.rulesets[].maximum_version`. The index currently rejects both. [Version requirements](https://github.com/diceframe/diceframe/blob/main/docs/plugins/EXTENDING_EN.md#set-version-requirements) · [Submission compatibility](https://github.com/diceframe/diceframe-plugins/blob/main/CONTRIBUTING.md#提交前核对版本兼容性)
- If you author from `content.plan.json`, check it with `python scripts/df_content.py doctor content.plan.json --work-dir .`, then build the `.dfplugin` with `python scripts/df_content.py package content.plan.json --work-dir .`. Run `doctor` again after editing the Plan or build output. [Toolchain guide](https://github.com/diceframe/diceframe/blob/main/tools/df_content/skill/SKILL.md)
- Updating, disabling, or uninstalling a content pack locked to a save can make that save read-only. Restore and enable the original version with its original contents to lift the restriction. [Save lock guide](https://github.com/diceframe/diceframe/blob/main/docs/plugins/EXTENDING_EN.md#why-is-my-save-read-only-after-a-pack-update)

## Migrating from V1 to V2

1. Assign stable canonical `local_id` values to rules, worlds, classes, items, and other resources.
2. Move `name_en`, `name_ja`, and full localized copies into `locales/<locale>/` overlays.
3. Preserve legacy and unknown user fields. Runtime V1 adapters continue to read them; only an explicit author/tool conversion writes V2 identity, and the original pack is not rewritten automatically.
4. Use `validate_content_module.py` as shown above to validate both the directory and archive. Switch languages to check localized text and fallback, then verify resource IDs, rules values, and save references.

Migration does not delete saves or rewrite old databases, and translated names never become identities.
Legacy V1 packs remain readable through compatibility adapters. Installing, loading, starting, or saving
a game does not rewrite the original pack. Creating a V2 representation is an explicit author/tool
migration operation.

See the runnable reference in the main repository: [starter-content-v2](https://github.com/diceframe/diceframe/tree/main/plugins/examples/starter-content-v2).

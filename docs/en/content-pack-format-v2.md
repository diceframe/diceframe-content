# Content Pack V2 Format, Localization, and Migration

[中文](../zh/content-pack-format-v2.md) | English

## Manifest and Resource Identity

The manifest uses independent version fields:

```json
{"schema_version":1,"content_schema_version":2,"locale_schema_version":1,"default_locale":"en"}
```

`schema_version` is the plugin manifest version; `content_schema_version` is the content resource model
(1 or 2); `locale_schema_version` is the typed locale overlay format (currently 1); and `default_locale`
is the package fallback. Unknown future versions are rejected. Resource identity is the `(owner, kind,
local_id)` tuple represented by `ResourceRef`, for example `core:item:longsword` or
`plugin:my-pack:item:moon_blade`. Canonical IDs include `fighter`, `longsword`, `chain_mail`,
`athletics`, and `str`; `longsword` may be displayed as `长剑`, `Longsword`, or `ロングソード`,
but the identity remains `longsword`.

Core resources live under `content/<kind>/`; locale overlays live under
`locales/<locale>/<kind>/`. Locale files may contain display and linguistic fields only. The validator
rejects mechanics, capability, and permission fields. V1 manifests remain installable, but new packs
should use the V2 schema.

## Localization Rules

Content V2 separates resource identity from display language. Every resource has a stable canonical
`id`; language data lives in a `locales/<locale>/` overlay. An overlay may change names, descriptions,
labels, prompts, and other display fields, but never dice systems, numeric values, capabilities,
permissions, default rules, or other deterministic mechanics.

- Lookup order: `exact` → `base` (such as `en-US` falling back to `en`) → package `default_locale` → its `base` → core display fields.
- Do not use `name_en`, `name_ja`, or a translated name as a resource identity.
- `damage_dice`, `ac_base`, and other mechanics belong only in core; putting them in locale is rejected.
- Rules and worlds use plain IDs and reject duplicate IDs across plugins. Ordinary items, classes, spells, NPCs, and character templates coexist through namespaced `ResourceRef` values.

## Copyable Item Example

```text
my-pack/content/items/moon_blade.json
my-pack/locales/en/items/moon_blade.json
```

Core: `{"id":"moon_blade","type":"weapon","damage_dice":"1d8"}`

Locale: `{"locale_schema_version":1,"locale":"en","target":{"kind":"item","id":"moon_blade"},"fields":{"name":"Moon Blade","description":"A blade that catches moonlight."}}`

## World Locale Example

World core owns the canonical `starter_lorebook` entry IDs, types, tiers, and other mechanics. A world
locale may only localize display fields by those stable IDs; it cannot replace the entry list or change
its mechanics:

```json
{"starter_lorebook":{"npc_guide":{"name":"Guide","keywords":["guide"],"content":"A local guide."}}}
```

`npc_guide` must already exist in the core world. World locale overlays may also provide
`world_name`, `description`, `world_setting`, and `starter_scene`; `suggested_difficulty` remains core.

## Migrating from V1 to V2

1. Assign stable canonical `local_id` values to rules, worlds, classes, items, and other resources.
2. Move `name_en`, `name_ja`, and full localized copies into `locales/<locale>/` overlays.
3. Preserve legacy and unknown user fields. Runtime V1 adapters continue to read them; only an explicit author/tool conversion writes V2 identity, and the original pack is not rewritten automatically.
4. Run the main-repository validator and locale mechanics snapshots before publishing the pack.

Migration does not delete saves or rewrite old databases, and translated names never become identities.
Legacy V1 packs remain readable through compatibility adapters. Installing, loading, starting, or saving
a game does not rewrite the original pack. Creating a V2 representation is an explicit author/tool
migration operation.

See the runnable reference in the main repository: [starter-content-v2](https://github.com/diceframe/diceframe/tree/main/plugins/examples/starter-content-v2).

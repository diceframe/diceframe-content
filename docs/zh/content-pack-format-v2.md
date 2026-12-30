# Content Pack V2 格式、本地化与迁移

中文 | [English](../en/content-pack-format-v2.md)

## 清单与资源身份

manifest 使用以下独立版本字段：

```json
{"schema_version": 1, "content_schema_version": 2, "locale_schema_version": 1, "default_locale": "en"}
```

`schema_version` 是插件 manifest 版本；`content_schema_version` 是内容资源模型（支持 1 或 2）；
`locale_schema_version` 是 typed locale overlay 格式（支持 1）；`default_locale` 是包级语言回退。
未知 future version 会被宿主拒绝。资源身份是 `(owner, kind, local_id)`，也就是 `ResourceRef`，
例如 `core:item:longsword` 或 `plugin:my-pack:item:moon_blade`；稳定 canonical ID 包括
`fighter`、`longsword`、`chain_mail`、`athletics` 和 `str`。`longsword` 可以显示为“长剑”、
`Longsword` 或“ロングソード”，但身份始终是 `longsword`。同一 owner 下的 kind/local_id
不得重复，不同 owner 可以复用 local_id。

资源 core 放在 `content/<kind>/`，语言 overlay 放在 `locales/<locale>/<kind>/`。locale 文件只能
提供展示与语言字段，校验器会拒绝 mechanics、权限和能力字段。V1 manifest 仍可安装，但新包应使用
V2 schema。

## 本地化规则

Content V2 将内容身份与显示语言分开。每个资源使用稳定的 canonical `id`，语言内容放在
`locales/<locale>/` overlay 中。overlay 只能覆盖 `name`、`description`、`label`、提示词和
其他展示字段，不能修改骰制、数值、能力、权限、默认规则或其他 deterministic mechanics。

- 查找顺序：`exact` → `base`（例如 `en-US` 回退到 `en`）→ 包的 `default_locale` → default 的 `base` → core 展示字段。
- 禁止使用 `name_en`、`name_ja` 或翻译后的名称作为资源身份。
- `damage_dice`、`ac_base` 等 mechanics 只能写在 core，写入 locale 会被宿主拒绝。
- 规则和世界使用 plain ID，跨插件重复会拒绝；普通 item、class、spell、npc 和 character template 使用 namespaced `ResourceRef` 共存。

## 可复制的道具示例

```text
my-pack/content/items/moon_blade.json
my-pack/locales/en/items/moon_blade.json
```

core 文件：

```json
{"id":"moon_blade","type":"weapon","damage_dice":"1d8"}
```

locale 文件：

```json
{"locale_schema_version":1,"locale":"en","target":{"kind":"item","id":"moon_blade"},"fields":{"name":"Moon Blade","description":"A blade that catches moonlight."}}
```

## 世界 Locale 示例

世界 core 拥有 canonical 的 `starter_lorebook` 条目 ID、类型、tier 和其他机制。世界 locale 只能按
这些稳定 ID 覆盖显示字段，不能替换条目列表或改变机制：

```json
{"starter_lorebook":{"npc_guide":{"name":"Guide","keywords":["guide"],"content":"当地向导。"}}}
```

`npc_guide` 必须已经存在于 core 世界。世界 locale 还可以提供 `world_name`、`description`、
`world_setting` 和 `starter_scene`；`suggested_difficulty` 始终由 core 提供。

## 从 V1 迁移到 V2

1. 为规则、世界、职业、道具等资源分配稳定的 canonical `local_id`。
2. 把 `name_en`、`name_ja` 和本地化全文复制拆到 `locales/<locale>/`。
3. 保留旧字段和未知用户字段；运行时由 V1 adapter 继续读取并兼容，迁移工具或作者明确转换后才写入 V2 identity，不会自动改写原包。
4. 运行主仓库 validator 与 locale mechanics snapshot；失败时不要写入新包。

迁移不删除用户存档、不重写旧数据库，也不把翻译名称重新当作身份。旧 V1 内容继续通过兼容适配器读取。
安装、加载、启动游戏或保存游戏都不会自动改写原始内容包。V2 表示只会由作者或明确的迁移工具主动生成。

可运行参考示例见主仓库 [starter-content-v2](https://github.com/diceframe/diceframe/tree/main/plugins/examples/starter-content-v2)。

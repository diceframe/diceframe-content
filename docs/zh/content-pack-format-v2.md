# Content Pack V2 格式、本地化与迁移

中文 | [English](../en/content-pack-format-v2.md)

要先做一场能开局的冒险，或在界面里把已有作品打包，见[创作与打包教程](guide.md#做你的第一场冒险)。本页用于手写或检查 `.dfplugin` 中的清单、资源和翻译文件。

## 清单与资源身份

manifest 使用以下独立版本字段：

```json
{"schema_version": 1, "content_schema_version": 2, "locale_schema_version": 1, "default_locale": "en"}
```

`schema_version` 是插件 manifest 版本；`content_schema_version` 是内容资源模型（支持 1 或 2）；
`locale_schema_version` 是语言覆盖文件的格式版本（支持 1）；`default_locale` 指定包的默认语言。
未知 future version 会被宿主拒绝。资源身份是 `(owner, kind, local_id)`，也就是 `ResourceRef`，
例如 `core:item:longsword` 或 `plugin:my-pack:item:moon_blade`；稳定 canonical ID 包括
`fighter`、`longsword`、`chain_mail`、`athletics` 和 `str`。`longsword` 可以显示为“长剑”、
`Longsword` 或“ロングソード”，但身份始终是 `longsword`。同一 owner 下的 kind/local_id
不得重复，不同 owner 可以复用 local_id。

在 `plugin.json` 的 `contributes` 中登记包内资源路径。原始资源放在 `content/` 下，语言覆盖文件放在
`locales/<locale>/` 下，并沿用资源在 `content/` 下的相对路径，例如 `items/moon_blade.json`。
旧内容模型（`content_schema_version: 1`）仍受支持，新包推荐使用 `content_schema_version: 2`。

## 本地化规则

Content V2 将内容身份与显示语言分开。每个资源使用稳定的 canonical `id`，语言内容放在
`locales/<locale>/` overlay 中。overlay 只能覆盖 `name`、`description`、`label`、提示词和
其他展示字段，不能修改骰制、数值、能力、权限、默认规则或其他 deterministic mechanics。

- 宿主依次尝试请求的语言标签、基础语言、`en`（适用于非中文请求）、包的 `default_locale` 及其基础语言。宿主会先按语言策略处理请求，例如把暂停支持的语言改为 `en`。
- 例如请求 `ja-JP` 时，如果没有 `ja-JP` 和 `ja` 覆盖文件，有 `en` 就先用 `en`，即使包的默认语言是 `de`。
- 每个资源只选一份覆盖文件，缺少的字段沿用 core。没有匹配的覆盖文件时，直接使用 core。
- 禁止使用 `name_en`、`name_ja` 或翻译后的名称作为资源身份。
- `damage_dice`、`ac_base` 等 mechanics 只能写在 core，写入 locale 会被宿主拒绝。
- 规则和世界使用 plain ID，跨插件重复会拒绝；普通 item、class、spell、npc 和 character template 使用 namespaced `ResourceRef` 共存。

## 可复制的道具示例

```text
my-pack/plugin.json
my-pack/config.schema.json
my-pack/content/items/moon_blade.json
my-pack/locales/en/items/moon_blade.json
```

`plugin.json` 登记道具文件，并声明包的默认语言和支持的语言。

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

`config.schema.json` 声明包的启用开关。

```json
{"type":"object","properties":{"enabled":{"type":"boolean","default":false,"ui":{"control":"switch"}}}}
```

`content/items/moon_blade.json` 保存道具的 ID 和伤害骰。

```json
{"id":"moon_blade","type":"weapon","damage_dice":"1d8"}
```

`locales/en/items/moon_blade.json` 提供名称和描述。

```json
{"locale_schema_version":1,"locale":"en","target":{"kind":"item","id":"moon_blade"},"fields":{"name":"Moon Blade","description":"A blade that catches moonlight."}}
```

从 DiceFrame 主仓根目录运行以下命令，将 `my-pack` 替换为包目录的路径。两次校验都应返回 `"ok": true`。

```bash
python scripts/validate_content_module.py my-pack --json
python scripts/package_plugin.py my-pack
python scripts/validate_content_module.py dist/plugins/my-pack-0.1.0.dfplugin --json
```

在 **内容 → 内容包** 导入生成的 `.dfplugin`，预览安装影响后安装并启用。

## 世界 Locale 示例

要在同一个包中添加世界，在 `plugin.json` 的 `contributes` 中加入 `"world_templates": ["content/worlds/moon_vale.json"]`。
在 `content/worlds/moon_vale.json` 中定义世界和初始资料条目。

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

`locales/en/worlds/moon_vale.json` 用 `target` 指向世界，在 `fields` 中翻译世界的显示字段，
并按已有的 `npc_guide` ID 翻译资料条目。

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

`fields` 还可提供 `description`、`world_setting` 和 `starter_scene`。资料条目列表、条目 ID、`type`、
`tier`、`default_rule` 和 `suggested_difficulty` 由 core 定义。

## DiceFrame 5.1 的扩展与打包

- 使用 `declared_contributions` 声明自定义数据类型（`content`）、声明式视图（`views`）、沙箱机制（`mechanics`）和定义补丁（`definition_patch`）。`contributes` 用来登记传统资源路径。5.1 仅在 `core:dnd2024` 运行时执行内容包的沙箱机制，启用此类包需单独确认，同时清单要声明 `mechanics.execute` 权限。 [扩展指南](https://github.com/diceframe/diceframe/blob/main/docs/plugins/EXTENDING_CN.md#给包增加新能力)
- 用 `min_app_version` 声明主程序最低版本，用 `requires.rulesets` 声明规则运行时依赖，用 `kind_schema_versions` 声明记录格式版本。投稿前核对目标版本和索引校验器的支持范围。例如 5.1 宿主接受 `definition_patch` 和 `requires.rulesets[].maximum_version`，索引暂拒绝这两项。 [版本要求](https://github.com/diceframe/diceframe/blob/main/docs/plugins/EXTENDING_CN.md#怎么写版本要求) · [投稿兼容说明](https://github.com/diceframe/diceframe-plugins/blob/main/CONTRIBUTING.md#提交前核对版本兼容性)
- 如果使用 `content.plan.json` 创作，通过 `python scripts/df_content.py doctor content.plan.json --work-dir .` 校验，再用 `python scripts/df_content.py package content.plan.json --work-dir .` 生成 `.dfplugin`。修改 Plan 或构建产物后需重跑 `doctor`。 [工具链说明](https://github.com/diceframe/diceframe/blob/main/tools/df_content/skill/SKILL.md)
- 更新、停用或卸载本局存档锁定的内容包，可能使存档进入只读状态。恢复并启用原版本和原内容可解除这项限制。 [存档锁说明](https://github.com/diceframe/diceframe/blob/main/docs/plugins/EXTENDING_CN.md#更新内容包后为什么存档变成了只读)

## 从 V1 迁移到 V2

1. 为规则、世界、职业、道具等资源分配稳定的 canonical `local_id`。
2. 把 `name_en`、`name_ja` 和本地化全文复制拆到 `locales/<locale>/`。
3. 保留旧字段和未知用户字段；运行时由 V1 adapter 继续读取并兼容，迁移工具或作者明确转换后才写入 V2 identity，不会自动改写原包。
4. 用上文的 `validate_content_module.py` 校验目录和成品。切换语言验证显示文字与缺译回退，并核对资源 ID、规则数值和存档引用。

迁移不删除用户存档、不重写旧数据库，也不把翻译名称重新当作身份。旧 V1 内容继续通过兼容适配器读取。
安装、加载、启动游戏或保存游戏都不会自动改写原始内容包。V2 表示只会由作者或明确的迁移工具主动生成。

可运行参考示例见主仓库 [starter-content-v2](https://github.com/diceframe/diceframe/tree/main/plugins/examples/starter-content-v2)。

# DiceFrame 文档

本仓库是 DiceFrame 面向用户与创作者的公开内容源：公告、法律文本、用户手册、部署说明与插件生态指南维护在这里，并由官网与客户端直接引用。与具体代码版本强绑定的功能契约、工程规范和架构文档保留在主仓库 [`diceframe/diceframe`](https://github.com/diceframe/diceframe/tree/main/docs)；官网仓库 [`diceframe/diceframe-site`](https://github.com/diceframe/diceframe-site) 只负责展示与导航，不保存另一份文档正文。

所有公开文档清单统一登记在 [`manifest.json`](manifest.json) 中，并通过 CI 强制校验中英 1:1 齐平、零孤儿文件与相对链接有效。

## 本仓库公开文档

| 分类 | 中文 | English |
| --- | --- | --- |
| 使用指南 | [使用指南](zh/guide.md) | [Guide](en/guide.md) |
| 使用指南 | [语音功能（可选）](zh/voice.md) | [Optional voice features](en/voice.md) |
| 部署运维 | [部署说明](zh/deploy.md) | [Deployment](en/deploy.md) |
| 部署运维 | [独立部署 WebUI](zh/standalone-webui.md) | [Standalone WebUI deployment](en/standalone-webui.md) |
| 扩展与创作 | [插件开发指南](zh/plugin-development.md) | [Plugin development](en/plugin-development.md) |
| 扩展与创作 | [Content Pack V2 格式、本地化与迁移](zh/content-pack-format-v2.md) | [Content Pack V2 format, localization, and migration](en/content-pack-format-v2.md) |
| 扩展与创作 | [插件索引与审核](zh/plugin-registry.md) | [Plugin registry](en/plugin-registry.md) |
| 扩展与创作 | [如何开设第三方商店](zh/community-store.md) | [Open a community store](en/community-store.md) |
| 扩展与创作 | [Bot Bridge 核心](zh/bot-bridge-core.md) | [Bot Bridge core](en/bot-bridge-core.md) |
| 扩展与创作 | [发布音色预设](zh/voice-pack-publishing.md) | [Publishing voice presets](en/voice-pack-publishing.md) |

## 主仓库中的版本绑定文档

| 内容 | 简体中文 | English |
| --- | --- | --- |
| 安装与多端入口 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/install.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/install.md) |
| AI 与界面设置 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/ai-settings.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/ai-settings.md) |
| 内容、角色与游玩 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/content-and-play.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/content-and-play.md) |
| 角色对话模式 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/character-dialogue.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/character-dialogue.md) |
| 规则与骰子 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/rules-and-dice.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/rules-and-dice.md) |
| 剧情计划、幕间与结团 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/run-story-and-finale.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/run-story-and-finale.md) |
| 恢复与幕间资源 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/resource-recovery.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/resource-recovery.md) |
| 插件与群聊适配器 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/plugins.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/plugins.md) |
| 玩家直连 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/direct-connect.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/direct-connect.md) |
| 应用更新与恢复 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/updates.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/updates.md) |
| 翻译维护政策 | [指南](https://github.com/diceframe/diceframe/blob/main/docs/zh/translations.md) | [Guide](https://github.com/diceframe/diceframe/blob/main/docs/en/translations.md) |
| 架构与开发契约 | [总览](https://github.com/diceframe/diceframe/blob/main/docs/README.md) | [Docs Map](https://github.com/diceframe/diceframe/blob/main/docs/README.md) |

公开公告和法律文件位于仓库根目录的 [`content/`](../content/)。修改公告时，依赖公告源的服务可能需要同步或重新部署；普通文档更新由官网直接读取，不需要复制到 DiceFrame Hub。

## 文档维护红线

- **只放公开用户/创作者文档**：开发内部实现细节、底层存储字段规范和临时施工计划留在主仓库 `docs/` 契约区或私有渠道，不放进本仓库。
- **双语 1:1 齐平**：所有公开文档必须同时提供 `docs/zh/<slug>.md` 与 `docs/en/<slug>.md`，并在 `docs/manifest.json` 和本页表格登记。
- **优先合并、拒绝碎片化**：小功能与补充说明直接并入对应主题文档，不另开十余行的碎文档。
- **严禁旧链接与内部链接**：统一使用 `https://diceframe.com/docs/<id>`（英文 `/en/docs/<id>`），不再使用旧版 `?doc=` 查询参数，也不得链接主仓 `docs/internal/`。
- **跨仓发布顺序**：新增跨仓文档时先合入本仓库，再更新 `diceframe-site/src/docs/documents.ts`，最后在主仓库或客户端中添加链接，避免 404。

# DiceFrame Content

DiceFrame 的公开内容仓库，包含公告、用户协议、隐私政策以及面向用户与创作者的公开文档。

## 仓库内容

- `content/`：公告、用户协议和隐私政策（由 `content/manifest.json` 校验哈希并作为发布源；主仓 `legal/` 仅保存离线快照）。
- `docs/`：中英文 1:1 齐平的用户手册、部署文档、语音文档与插件生态指南（由 `docs/manifest.json` 统一登记，官网与 DF Agent 直接读取）。与具体代码版本强绑定的功能契约、工程规范与架构说明保留在主仓库 [`diceframe/diceframe`](https://github.com/diceframe/diceframe/tree/main/docs)；官网 [`diceframe/diceframe-site`](https://github.com/diceframe/diceframe-site) 只负责展示和导航。

## 访问入口

- 官网文档站：<https://diceframe.com/docs/guide>（[English](https://diceframe.com/en/docs/guide)）
- 文档目录：[docs/README.md](docs/README.md)
- 公告原文：`https://raw.githubusercontent.com/diceframe/diceframe-content/main/content/announcements/zh.md`
- 用户协议：`https://raw.githubusercontent.com/diceframe/diceframe-content/main/content/legal/terms/1.1/zh.md`
- 隐私政策：`https://raw.githubusercontent.com/diceframe/diceframe-content/main/content/legal/privacy/1.2/zh.md`

## 本地校验

提交文档或内容修改前运行：

```bash
python scripts/verify_content.py
```

脚本会校验公告与法律文件的 SHA-256、检查 `docs/manifest.json` 与 `docs/{zh,en}/*.md` 是否 1:1 齐平，并拦截断裂的相对链接、旧版 `?doc=` 链接以及对内部文档的非法引用。

# 社区集市架设指南

[English](../en/community-store.md)

社区集市适合持续分享一组冒险、角色卡或资料包。只分享一个作品时，可把 `.dfplugin` 发给玩家本地导入。希望进入内置集市，请走[官方索引投稿流程](plugin-registry.md)。

| 方式 | 用途 | 所需环境 |
| --- | --- | --- |
| 静态集市 | 展示、订阅、安装和更新 | GitHub Pages、Cloudflare Pages 或其他静态 HTTPS 站点 |
| 互动集市 | 额外支持点赞、评分和跨设备收藏 | 公网域名、Docker Compose 服务器和隐私说明 |

两种方式都可从 [DiceFrame Bazaar](https://github.com/diceframe/diceframe-bazaar) 模板开始。请先在 DiceFrame 测试你有权分发的只读静态 `.dfplugin`。社区集市只接受静态内容包，带脚本、可执行机制或预构建界面的包需通过其他途径分发。

## 方案一：用 GitHub Pages 架设静态集市

1. 在[模板仓](https://github.com/diceframe/diceframe-bazaar)点 **Use this template → Create a new repository**，创建公开仓库。
2. 修改 `bazaar.yml` 的 `name`。将测试过的 `.dfplugin` 放入 `packs/` 第一层，每个包 ID 只放一个版本。
3. 打开仓库的 **Settings → Pages → Build and deployment**，将 **Source** 设为 **GitHub Actions**。到 **Actions → Build and deploy bazaar → Run workflow**，在 `main` 运行一次。以后推送到 `main` 会自动部署。
4. 从部署详情复制站点地址，在末尾加 `store.json`，例如 `https://your-name.github.io/your-bazaar/store.json`。在 DiceFrame 的 **内容 → 内容包集市 → 社区集市** 中预览并添加。可先打开[示例目录](https://diceframe.github.io/diceframe-bazaar/store.json)试订阅。

<details>
<summary>用 Cloudflare Pages 或自己的静态服务器</summary>

在模板仓的根目录用 Python 3.11 或更新版本运行：

```sh
python -m pip install -r requirements-build.txt
python -m tools.build_bazaar
```

用 Cloudflare Pages 的 Direct Upload 上传 `dist/` 的内容，或把它们按原结构放入 Nginx/Caddy 站点。放在 `club/` 子目录时，订阅地址为 `https://example.org/club/store.json`。目录、归档和封面都要从同一公网 HTTPS 站点直取。使用标准端口 443，允许客户端请求未压缩正文，避免登录或重定向。分享链接时使用完整的 `store.json` 地址。

</details>

## 方案二：用 Docker Compose 架设互动集市

1. 克隆[模板仓](https://github.com/diceframe/diceframe-bazaar)，准备 `packs/` 和 `bazaar.yml`。让公网域名指向运行 Docker Compose 的服务器，开放 80 和 443 端口。
2. 运行上面的本地构建命令，生成 `dist/`。复制 `.env.example` 为 `.env`，填写 `BAZAAR_DOMAIN`。
3. 复制 `privacy.example.txt` 为 `privacy.txt`，填入运营者、联系方式、实际收集的数据、用途、日志与备份保留期限及删除方式。
4. 运行以下命令：

```sh
docker compose up -d --build
```

模板自带 Caddy，自动申请并续期 HTTPS 证书。它会转发请求方法、路径和 Authorization 请求头。SQLite 存在私有 Docker 卷中，更新时保留该卷。发布前核对同源的 `/store.json`、`/privacy` 和 `/api/v1/status`。

默认提供点赞、评分和收藏同步。只开点赞和评分时，在 Compose 文件里 `bazaar` 服务的 `command` 列表追加以下四项，再运行 Compose：

```yaml
      - --feature
      - likes
      - --feature
      - ratings
```

若使用现有 HTTPS 反代，请保留方法、路径、正文和 Authorization 请求头，避免缓存私有响应或记录凭据、配对码。运营者需管理限流、刷票和私有数据库备份。

## 上新、更新与下架

- **上新**。把包放入 `packs/` 后重新部署。发布前核对分发授权和最低客户端版本。
- **更新**。保留包 ID 并提高数字版本号，例如从 `1.0.0` 升为 `1.0.1`。同版本换归档会被判为冲突。手动发布时先上传新归档和封面，再替换原地址的 `store.json`。
- **暂停或下架**。在 `bazaar.yml` 为包标记 `paused` 或 `withdrawn`。条目停止安装和更新，已安装内容和存档保留。如果静态站还需停止直接下载，请移除托管归档和相应缓存。
- **封面**。在包内 `plugin.json` 顶层加 `"cover": "assets/cover.webp"`。可用单帧 WebP、PNG 或 JPEG，最多 8 MiB、最长边 8192 像素、总像素 2400 万。构建器生成去除元数据的 JPEG 缩略图及摘要，原图仍随包分发。
- **更新互动集市**。运行 `python -m tools.build_bazaar --output dist.next`，停止 Compose 服务，将旧 `dist` 移开，把 `dist.next` 改名为 `dist`，再启动 Compose。继续使用原订阅地址，保留数据库卷。

```yaml
name: 松林社团
packages:
  pine-harbor:
    status: paused
    stats:
      downloads_total: 12
```

旧式自动导入包可用 `python -m tools.build_bazaar --convert` 发布只读副本，原包保留。发布前请验证转换后的内容。

## 玩家如何订阅和使用互动

- 在「社区集市」选择「添加集市」，预览 `store.json` 后核对名称、网址和条目数。运行 DiceFrame 的主机在访问或操作时会联系运营方，请只添加可信地址。
- 选择集市，核对 ID 和版本后安装。新包默认停用，可在「我的内容包」中启用。更新请从原订阅进入。
- 阅读运营方隐私说明后再创建匿名身份。点赞和评分计入汇总。收藏默认在本机，开启「同步收藏」会同步后续操作，原有本机收藏不会上传。
- 在旧设备生成配对码，并在订阅同一集市的新设备使用。配对码十分钟内一次有效。配对设备可删除整个身份，请勿转发配对码。
- 「断开本机」撤销当前设备。「删除此集市身份」删除远端互动记录并断开全部配对设备。仅移除订阅或忘记本机身份会清除本机连接，运营方仍保留远端记录。

## 进阶与排障

- 预览失败时，从运行 DiceFrame 的主机检查 HTTPS 证书、目录直连和响应内容。若只缺封面，核对 `covers/<sha256>.jpg`。可从 **设置 → 关于与维护 → 集市封面缓存** 清理本机缩略图。
- 来源冲突时，请从原订阅更新。同一包 ID 只能安装一份，重加订阅不能修复更新权限。
- 自行编写发布器或互动服务时，参阅[静态目录协议](https://github.com/diceframe/diceframe/blob/main/docs/plugins/COMMUNITY_STORE_V1.md)和[互动接口说明](https://github.com/diceframe/diceframe/blob/main/docs/plugins/STORE_INTERACTIONS_V1.md)。

# AI 角色参考与合成工作台（全量离线本地版）

集 **原创角色卡（1,000 张）**、**动作姿势与深度图（1,439 组）**、**服装穿搭（3,224 套）** 与 **人像发型参考（1,499 位）** 于一体的本地角色参考图库与 AI 合成工作台。全部 **7,162 条索引数据 / 17,542 张高清图片与缩略图** 均已内置于本地目录，开箱即可纯离线浏览。

## 数据规模

| 图库模块 | 数据条数 | 说明 |
| --- | --- | --- |
| 原创角色卡 | 1,000 张 | 正/侧/背三视图 + 服装拆解，含色卡与标签检索 |
| 动作姿势库 | 1,439 张 | 3D 素体白模与对应深度图（Depth），多视角分组 |
| 服装穿搭库 | 3,224 套 | 写实穿搭 1,407 + 中国历代 57（227 视角）+ 动漫 1,320 + 二次元 440 |
| 人像颜值库 | 1,499 位 | 正脸参考与 51 种发型分类，CC0 1.0 |

所有索引 JSON 均已指向仓库内相对路径（`img/` 与 `thumbs/`），无外链图片依赖，无第三方访问统计脚本。

## 快速启动

需要 **Node.js 20+**。直接运行一键启动脚本即可：

```bash
./start.sh
```

若默认端口 `5173` 被占用，脚本会自动顺延查找空闲端口；也可以手动指定端口：

```bash
PORT=5180 ./start.sh
```

启动后可访问：

- **图库总览**：`http://127.0.0.1:5173/`
- **AI 角色合成台**：`http://127.0.0.1:5173/studio`
- **角色卡创作台**：`http://127.0.0.1:5173/character-studio`
- **API / 本地 ComfyUI 配置**：`http://127.0.0.1:5173/settings`
- **本地 MCP 端点**：`http://127.0.0.1:5173/mcp`（Streamable HTTP，只读免 Key）

## 主要特性

- **双模式角色合成台**：支持「自由组合（人像 + 服装 + 姿势）」与「角色卡模式（角色卡 + 姿势）」切换，支持附加参考图上传、拖拽、剪贴板粘贴。
- **多模型直连与本地 ComfyUI**：支持 Google Gemini、OpenAI GPT Image、阿里云百炼 Qwen、字节火山方舟 Doubao 与本地 ComfyUI，生成记录保存于浏览器 IndexedDB；Vite 开发服务内置 `/api/proxy` 与 `/comfy` 同源转发。
- **默认安全模式（SFW）**：默认隐藏 18+ 敏感姿势与服装分类，可按需手动切换。
- **本地 MCP 服务**：暴露 `get_gallery_stats`、`search_characters`、`search_poses`、`search_costumes`、`search_portraits`、`get_item_detail`、`compose_character_recipe`、`build_character_sheet_prompt` 共 8 个只读工具。
- **多语言界面**：内置中文 / English / ไทย / 한국어。

## 常用命令

```bash
# 安装依赖
npm install

# 启动本地开发服务
npm run dev -- --host 127.0.0.1 --port 5173

# 类型检查与生产构建
npm run build

# 运行测试
npm test

# 校验本地图片完整性
python3 scripts/verify.py
```

## 目录说明

- `src/`：前端页面、组件、状态管理、多语言与 AI 协议客户端（React 19 + Vite 8 + Tailwind CSS 4 + TanStack Router）
- `functions/`：`/mcp` 服务与 `/api/proxy` 同源代理实现
- `data/`：四库索引数据与多语言标签（`i18n/`）
- `img/` / `thumbs/`：17,542 张全本地高清图与缩略图（含 `costume-anime/`、`costume-gia-anime/`）
- `comfyui_plugin/`：ComfyUI 自定义节点与工作流插件
- `skills/`：Agent 参考图检索技能定义
- `scripts/`：素材校验、外链二次元服装本地化（`localize_external_costumes.py`）与构建脚本
- `start.sh`：一键本地启动脚本

## 免责声明与许可

- 本项目仅供个人学习、人体动态研究与合法艺术创作使用，严禁用于违法违规或侵害他人肖像权/隐私权的用途。
- 代码遵循根目录 [LICENSE](LICENSE)（MIT License）。
- 图库中 Shisei 历史服饰数据说明见 `data/shisei/NOTICE` 与 `data/shisei/LICENSE-images`；其余参考素材的原始权利归各自创作者所有，请遵守相应来源条款。

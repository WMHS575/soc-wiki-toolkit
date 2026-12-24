# GAC_GameUnpack_AI_Kit · 拆包工具包

把国服/本地客户端拆包、解析数据表与语言表、产出中文 Wiki（含导航、搜索、美术素材）的便携工具包。

## 这个仓库里有什么

- **源码与文档**：`scripts/`（portal / publish / check_delivery / doctor 等）、`docs/`、`skills/`、`site/wiki_app/`（前端）、启动脚本与说明（`README_先读我.md`、`AI_START_HERE.md`、`AGENTS.md`）。
- **完整可运行包（推荐给同事直接用）**：到 [Releases](../../releases) 下载 `GAC_GameUnpack_AI_Kit_<日期>_win64.zip`（约 174MB，含 `runtime/python`、`runtime/dotnet`、`tools/`）。解压 → 双击 `SETUP.cmd` 检查环境 → 按 `README_先读我.md` 使用。
- 仓库**不含** `runtime/`、`tools/`（体积大，走 Release zip）和当前的游戏内容（`poe2-cn` 的页面/素材/配置在 [WMHS575/soc-wiki](https://github.com/WMHS575/soc-wiki) 维护）。

## 本地更新如何同步到 GitHub

- 本机工具包目录（`D:/工作文件/SKILL/拆包/GAC_GameUnpack_AI_Kit_20261217_win64`）已 `git init` 并关联本仓库 `origin/main`，只跟踪源码文件（`.gitignore` 排除 runtime/tools/work/site 内容/游戏配置）。
- 在 `SOC-Wiki-运维/` 里：
  - `python toolkit_sync.py check` —— 看本地工具包相对 GitHub 的改动；
  - `python toolkit_sync.py sync` —— 把本地改动 commit + push 到本仓库（已挂进每 10 分钟的计划任务 `SOC-Wiki-GitHub-Sync`）；
  - `python toolkit_sync.py dist` —— 重建干净分发 zip 并上传新的 GitHub Release（`toolkit_dist.py release`）。
- 发布 zip 时按目录重新生成 `BUILD_INFO.json` / `MANIFEST.json` / `SHA256SUMS.txt`（格式与原包一致）。

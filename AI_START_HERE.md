# 给新电脑上的 AI

你在一个可迁移的本地游戏拆解工作区。收到“游戏名 + 本地目录”后，使用随包工具处理这个游戏，产出沿用当前 GAC Wiki 样式的完整可浏览版本。

首先阅读 `AGENTS.md`、`skills/game-build-wiki-builder/SKILL.md`、`docs/WORKFLOW.md` 和 `docs/TOOL_ROUTES.md`。用 `PYTHON.cmd scripts/doctor.py` 检查环境，然后执行：

```powershell
.\PYTHON.cmd scripts/intake.py --name "用户给出的游戏名" --path "用户给出的本地目录"
```

脚本自动生成 slug、包体清单、引擎线索、工作目录和空配置，不生成虚假的游戏内容。它输出的 `work/<slug>/task.json` 是后续任务配置。引擎线索只是候选，要复核。

按引擎调用 `scripts/extract.py`、`scripts/ue_export.py` 或随包工具。优先提取语言表、实体/效果/制作/掉落表、UI 图标、地图、程序集/脚本。针对这个游戏写适配代码，把原始记录和引用关系整理到 `work/<slug>/normalized/`。未知游戏的格式和语义仍需你实际调查，不存在通吃所有游戏的固定生成器。

生成 `site/wiki/games/<slug>/*.md`，用 `templates/page.md` 的 YAML 元信息。页面分总览、系统、实体索引、实体详情、世界/关卡/流程、参考来源，按游戏实际内容展开；不适用的类别不要强行加。把技术说明和未解决问题放在 work；保留可追溯的简洁引用。

在 `configs/games/<slug>.yaml` 更新展示名、版本和简短介绍；在 `configs/wiki/directory_layouts/<slug>.yaml` 写可折叠目录，格式见 `docs/OUTPUT_CONTRACT.md`；在 `configs/wiki/references/<slug>.yaml` 注册引用。

```powershell
.\PYTHON.cmd scripts/publish.py --game <slug>
.\PYTHON.cmd scripts/check_delivery.py --game <slug>
.\START_WIKI.cmd
```

默认访问 `http://127.0.0.1:8000/wiki`。如果 8000 已被占用，使用 `PYTHON.cmd scripts/serve.py --port 8010`。检查 skill 的完成度、数值覆盖和详情密度报告，处理问题后再交付。最终提供打开方式、文件位置、覆盖范围、来源版本、未解内容和验证结果。

本包初始没有任何真实游戏页面、游戏素材、历史提取结果、游戏映射或密钥。不要寻找原电脑的资料作为前提。需要公开资料时在当前任务中重新访问、核对并登记。

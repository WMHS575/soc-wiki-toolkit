# 完整拆解流程

## 1. 输入与版本

输入为游戏名和安装目录。用 intake 建立工作目录；查找 manifest、Build/version、可执行文件版本及包头。记录构建标识和取证时间。不要运行游戏。文件数量大时保留流式清单和有上限的候选列表，不把整个目录、多个大型 bundle 同时载入内存。

## 2. 选择提取方法

- 有可读 CSV/JSON/XML/INI/Lua/文本：先整理表格、语言表和引用链。
- Unreal：判断 pak 或 IoStore（utoc+ucas），确认引擎版本，先列包，再少量导出 UI/语言表/DataTable/DataAsset；需要的 usmap 必须和构建匹配。repak 只处理 pak，不能拿它替代 IoStore 解析。试导出可读后扩展范围。
- Unity Mono：UnityPy 提取资产、语言表、MonoBehaviour 类型树；ILSpy 对 Managed 程序集作静态补充。对象引用关联图标、prefab、属性和显示名称。
- Unity IL2CPP：保留 GameAssembly 和 global-metadata 的配对版本；使用 Cpp2IL 试探。类型树失败时记录具体对象和版本，不能从一个 DLL 字符串推定全部规则。
- Godot：PCK 可先解容器；加密、脚本字节码和导入纹理需要版本匹配的额外解析工具。PCK 条目名不是玩法说明。
- ZIP/JAR/APK：先列档案，只提取有关的语言、表格和素材；JAR 的代码语义可另用 Java 反编译工具。
- NeoX/NXPK：只有包头和条目布局匹配随包 parser 时才使用；不把不同 NPK 格式视为同一种。MPK/索引容器要先复核版本和偏移。
- 自定义/未知：读魔数、目录索引和小样本，建立最小解析器；不要用一条 strings 扫描替代结构化解码。

## 3. 保留证据并核对字段

工作目录建议含 `raw/`、`normalized/`、`scripts/`、`logs/`。每条事实保留稳定 ID、源文件、对象/表/行、关联字段、值、单位、条件、来源版本。建立 ID→语言→效果→图标→获得方式关联。区分基础数值、升级数值和公式计算结果；反向倍率的含义要核对。记录成功数、失败数、未知字段和实际覆盖分母，不能只报告导出文件数。

不能解的内容在 blockers 中记录原因、尝试、下一步和对 Wiki 的影响。静态配置、脚本推断、公开说明、实际运行/服务器结果分开表述。客户端文件只支持客户端静态证据。

## 4. 生成正文和页面

按用户能查询的问题组织页面。总览说明游戏和主要系统；索引提供分组和详情链接；详情写名称、作用、数值、单位、条件、获得与使用。开放世界有地图、资源、制作、建筑、敌人等；章节游戏有世界/关卡顺序、检查点、能力、交互、剧情与对白；卡牌或表格密集游戏有每个实体的具体值。不要为凑类别而写空页。

尚未确认的字段留在 work，不在前台展示原始键名充数；可读的已确认资料仍正常出版。中文优先官方译名，缺失时首次写“中文解释（英文原名）”。没有依据时保留英文，不编造。

需要补充官方/公开资料时重新浏览、核对版本、登记链接和访问日期。优先补名称、章节流程和玩家可见解释，不覆盖更强的同版本文件证据。引用格式及文件格式见 OUTPUT_CONTRACT。

## 5. 发布与检查

publish 生成相对路径的导航和搜索清单。serve 扫描页面变更并读取配置，沿用随包前端，不依赖数据库、向量服务、API key 或旧前台索引。重启时仍能使用。

check_delivery 必须检查页内链接、目录链接、引用和媒体；对适用内容运行 skill 的完整度、数值覆盖、详情密度与前台泄漏检查。用浏览器查真实页面、图片、表格和目录折叠。脚本检查不能判断每条事实的语义：AI 还须抽查原始值、关联链和各类别覆盖。

最终用 `work/<slug>/delivery.json` 记录已覆盖、部分覆盖、阻塞类别、数量和分母、文件版本、运行命令、测试结果。只有完成的范围才可称完成；加密或私有数据受阻时交付可读部分并明确缺口。

## 4.1 美术素材（与数据表同批）

只要客户端有可读图片资源，拆包任务必须同批产出：技能图标 ↔ 技能页、怪物/NPC 图、物品图标、地图图标。标准链路（poe2-cn 已验证）：

1. 用 `_.index.bin` 路径索引 + 表字段定位图片路径（如 ActiveSkills 图标列、BaseItemTypes→ItemVisualIdentity、NPCPortraits、EndgameMapPinIcons/ContentVisualIdentity）。
2. 取 DDS 字节 → Pillow 转 PNG（可压尺寸：NPC 256 / 物品 128 / 技能 96）→ 写入 `site/wiki/media/<slug>/<category>/`。
3. 页面引用 `/wiki-files/media/<slug>/...` 并注明来源；无法产出的类别（无 2D 肖像、索引缺失）要在素材索引页写明原因。
4. 发布链路需把 `site/wiki/media/**` 纳入 manifest、approved.zip、部署 order 与校验；只放草稿不接链路会被 check_delivery 报 missing media。

poe2-cn 实测：4,565 张 PNG（技能 1,209 / 物品 3,196 / NPC 115 / 地图 45）；脚本见 `SOC-Wiki-草稿/poe2-cn/art-extract.mjs` / `dds_to_png.py` / `art-pages.mjs` 与 `SOC-Wiki-运维/section_release.py`。

## 6. GitHub 上传标准（多人协作，2026-12-24 起）

拆包成果统一上传到 GitHub 内容仓库 `WMHS575/soc-wiki`（私有）：`site/wiki/games/<game>/*.md` + `site/wiki/media/<game>/...` + `configs/**`；工具包本身在 `WMHS575/soc-wiki-toolkit`（源码 + Release 完整 zip）。完整标准见 soc-wiki 仓库的 `CONTRIBUTING.md`，要点：

1. **不走 main**：从 `main` 开分支（`add/<game>-<module>` / `fix/<slug>` / `asset/<game>-<category>` / `regen/<date>-<module>`）→ 提交 → 开 PR → 审阅合并；合并后服务端每 10 分钟自动 `pull → verify → prepare → deploy → verify`（校验不过不上线）。
2. **只动自己的范围**：一个 PR 只做一件事（一个模块/一批补页/一批素材）；不要顺手改别人的页面，不要全量重跑生成器覆盖他人页面。
3. **命名**：页面文件名 `^[a-z0-9][a-z0-9_-]*\.md$`（小写 ASCII+连字符）；frontmatter 必填 `title/page_type/nav_group/order/status`（`status` 用 `node status_finalize.mjs` 生成，不手写）；新页面必须挂进 `configs/wiki/directory_layouts/<game>.yaml`（显式 `- page:` 或 `include_group` 覆盖其 `nav_group`）。
4. **引用与素材**：`{{cite:key}}` 的 key 先在 `configs/wiki/references/<game>.yaml` 注册；媒体放 `site/wiki/media/<game>/<category>/`、PNG 小写命名、页面用 `/wiki-files/media/<game>/...` 引用（`alt`+`loading="lazy"`），媒体走 Git LFS。
5. **新游戏/新模块**：新建独立 `<game>` slug（`site/wiki/games/<new>/` + 4 个配置 + `site/wiki/media/<new>/`），不要往 `poe2-cn` 里混。
6. **提交前必过**：`node status_finalize.mjs`（或 `--check`）+ `"<KIT>/runtime/python/python.exe" verify_draft.py "<KIT>"` 退出码 0；PR 上还会跑轻量 CI（`tools/ci_check.py`：命名/frontmatter/目录挂载/链接/引用/媒体/占位符）。不要提交 `work/`、`_backup/`、`node_modules/`、`__pycache__/`。

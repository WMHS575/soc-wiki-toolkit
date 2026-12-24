# 工具与命令

实际随包文件以根目录 TOOLS.json 为准。当前快照主要携带现有工具；新版本游戏必要时到对应官方项目更新。随包许可证保留在各工具和 Python 包的目录内。

| 类型 | 工具 | 用途与限制 |
|---|---|---|
| 通用工作区 | Python 3.12 x64、stdlib、pip、依赖 | 包内运行，不依赖旧 venv；库版本见 requirements.lock.txt |
| Unreal pak | repak | 列 pak 目录和导出原始资产，不解析 IoStore，也不自动解释 DataTable |
| Unreal pak/IoStore | Ue4Export + .NET 8 | CUE4Parse 导出 JSON、纹理和原始资源；需要匹配引擎及必要的 usmap/密钥 |
| Unreal 交叉核对 | FModel | 资产浏览或替代导出；用 START_FMODEL.cmd 启动，包内含所需 WindowsDesktop runtime；首次运行需配置新游戏 |
| Unreal 模型/动画 | UE Viewer/umodel（如 TOOLS.json 标明已包含） | 兼容版本导出 PSK/PSA；不能保证支持 UE5、加法动画或所有定制格式 |
| Unity 资产 | UnityPy、Pillow、纹理解码库 | bundle、assets、TextAsset、Sprite、Texture2D、可读类型树 |
| .NET 程序集 | ILSpy、dnfile、dncil | Managed 程序集与 IL 静态解析；不执行游戏程序集 |
| Unity IL2CPP | Cpp2IL | 小样本恢复元数据和候选结构；匹配二进制和 metadata，不保证全部还原 |
| NeoX NXPK | nxpk_parser.py、npk_extract.py | 仅匹配 NXPK 条目布局的变体；zlib/lz4 和已知简单加密分支，未知变体需适配 |
| MPK | mpk_extract.py | 版本 3/4 索引的原始条目提取；不自动解压/解码内层容器 |
| 二进制表 | bindict.py | 一个已验证过的标签布局解析器；先确认标签、偏移和长度，小样本成功后扩展 |
| 字节码/二进制 | xdis、capstone、zstandard、lz4 | 静态解析与解压；私有 opcode 映射须按新游戏核对，禁止执行提取脚本 |
| Godot PCK | extract.py --route pck | 独立 PCK v1/v2 的未加密目录与条目；嵌入式、新版或加密包需适配 |
| ZIP/JAR/APK | extract.py --route zip | 安全路径和字节预算，按 pattern 提取；代码和资源语义需后续解析 |

## 常用命令

均在工具包根目录执行。下面的参数是占位格式，AI 要换成当前任务中核实的值。

```powershell
.\PYTHON.cmd scripts/intake.py --name "游戏名" --path "E:\Games\Game"
.\PYTHON.cmd scripts/extract.py --game game_slug --source "E:\Games\Game\data.bundle" --route unity
.\PYTHON.cmd scripts/extract.py --game game_slug --source "E:\Games\Game\archive.zip" --route zip --pattern "*localization*"
.\PYTHON.cmd scripts/extract.py --game game_slug --source "E:\Games\Game\game.pck" --route pck
.\tools\repak\repak.exe list "E:\Games\Game\Content\Paks\package.pak"
.\PYTHON.cmd scripts/ue_export.py --game game_slug --paks "E:\Games\Game\Content\Paks" --engine UE5_4 --assets "work\game_slug\assets.txt" --mappings "work\game_slug\version.usmap"
.\runtime\dotnet\dotnet.exe tools\ilspy\ilspycmd.dll -p -o work\game_slug\raw\decompiled "E:\Games\Game\Game_Data\Managed\Assembly-CSharp.dll"
.\tools\cpp2il\Cpp2IL.exe --help
.\PYTHON.cmd scripts/npk_extract.py --game game_slug --source "E:\Games\Game\res.npk"
.\PYTHON.cmd scripts/mpk_extract.py --game game_slug --index "E:\Games\Game\Resources.mpkinfo" --data "0=E:\Games\Game\Resources.mpk"
```

直接调用 dotnet 工具时若系统没有 .NET，可先在 PowerShell 设置 `$env:DOTNET_ROOT=(Resolve-Path '.\runtime\dotnet').Path` 和 `$env:DOTNET_PROCESSOR_COUNT='2'`。ue_export 已自动使用包内运行时并限制并发。repak `--help` 和 `list --help` 给当前快照的完整选项；不要把不存在的参数写到命令中。

Ue4Export 的 assets.txt：每行一个核实过的资产路径，格式头可用 `[Text]`、`[Texture]`、`[Raw]`。先写一小组语言表、DataTable、图标和地图。不要第一次就用全目录 `*` 导出。AES key 只放当前任务的本地 key 文件，用 `--key-file` 传入，不打印或放入可分享的 Wiki。

## 可选扩展

- Blender + io_scene_psk_psa：只在需要真实动作预览时安装相互兼容的版本。随包 `scripts/blender/render_psk_psa_preview.py` 支持 PSK/PSA；先运行 `blender --background --python ... -- --help` 查看脚本参数，限制渲染线程与代表动作数量。没有正确 mesh/skeleton/动画配对时不能生成可信预览。Blender 本体与插件未捆绑。
- FFmpeg：需要视频切帧或转码时安装。批处理先核对版本，使用 `-threads 2` 等限额。
- JDK 和 Java 反编译器：只有 JAR 的程序逻辑需要进一步静态分析时才安装。
- Godot 专用恢复/导入资源解析器：从官方项目取得匹配版本后作可选补充。
- 大型 .NET SDK：只在实际修改/编译工具源码时安装；已编译程序用包内 runtime 就可以运行。
- Oodle 原生库不随包分发。如果目标包使用 Oodle 压缩，按所用工具的说明配置从获授权来源取得的兼容库。

## 官方项目

- [Python](https://www.python.org/)
- [.NET](https://dotnet.microsoft.com/download)
- [Ue4Export](https://github.com/CrystalFerrai/Ue4Export)
- [FModel](https://github.com/4sval/FModel)
- [CUE4Parse](https://github.com/FabianFG/CUE4Parse)
- [repak](https://github.com/trumank/repak)
- [UnityPy](https://github.com/K0lb3/UnityPy)
- [ILSpy](https://github.com/icsharpcode/ILSpy)
- [Cpp2IL](https://github.com/SamboyCoding/Cpp2IL)
- [UE Viewer](https://www.gildor.org/en/projects/umodel)
- [Blender](https://www.blender.org/download/)
- [io_scene_psk_psa](https://github.com/DarklightGames/io_scene_psk_psa)
- [FFmpeg](https://ffmpeg.org/download.html)

本包没有游戏 usmap 或私有密钥，不自动注入进程收集这些文件。AI 在当前游戏遇到缺口时记录构建版本、所需文件和可继续的范围。

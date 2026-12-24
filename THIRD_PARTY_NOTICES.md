# 第三方组件记录

本包将已有工具和公开发行的运行库整理成供新电脑使用的快照。各组件的版权及许可归原作者，包内原有许可证和 notices 文件保持完整。

- Python：`runtime/python/LICENSE.txt`。
- .NET：`runtime/dotnet/LICENSE.txt`、`runtime/dotnet/ThirdPartyNotices.txt`，以及 shared 目录中的原始说明。
- Python 依赖：每个 `runtime/python/Lib/site-packages/*.dist-info/` 中的 METADATA、LICENSE 或 licenses；准确版本见 requirements.lock.txt。
- Ue4Export：`tools/Ue4Export/license.txt`；完整用法见同目录 readme.md。项目使用的 CUE4Parse 与相关转换、纹理及压缩依赖保留原文件。
- repak：`tools/repak/LICENSE-MIT`、`LICENSE-APACHE`；不随包分发 Oodle 原生库。
- UE Viewer：`tools/umodel/LICENSE.txt`，用法和版本见 readme.txt。
- FModel：`tools/FModel/LICENSE`、`NOTICE`，项目地址见 TOOLS.json。
- Cpp2IL：`tools/cpp2il/LICENSE`，项目地址见 TOOLS.json。
- ILSpy：`tools/ilspy/LICENSE`，项目地址见 TOOLS.json。

此记录区分工具快照与游戏资料。本包没有游戏安装文件、提取素材、私有映射或私有密钥。它也不包含 AI 服务账号。

# 输入输出约定

`work/<slug>/task.json` 记录游戏名、本地安装位置、包体扫描和引擎候选。修改 task 的路径即可在同一电脑重新定位安装目录；移动整个工具包不需要更改脚本。

## 游戏配置

`configs/games/<slug>.yaml`：

```yaml
slug: sample_game
name_zh: 游戏名
name_en: Game Name
latest_version_label: 已核对的构建版本
summary: 已核对的简短介绍
```

sample_game 仅为格式示意；初始包不携带这个游戏。

## 页面

`site/wiki/games/<slug>/overview.md`、`items/index.md`、`items/<id>.md` 等。YAML 字段包括 `title`、`page_type`（overview/system/index/detail/world/references）、`nav_group`、`order`、`frontstage_hidden`（默认 false）、`status`（draft/verified/partial）。所有路径和 slug 使用小写英数字、下划线或连字符，目录可以多层。

引用写 `{{cite:source_key}}`；参考页正文写 `{{reference_list}}`。`configs/wiki/references/<slug>.yaml` 格式：

```yaml
sources:
  - key: local_build
    title: 本地构建，写实际核对的版本
    kind: local
    date: YYYY-MM-DD
  - key: official
    title: 对应的官方资料标题
    url: https://example.com/verified-page
    date: YYYY-MM-DD
```

详细本地路径和对象记录放 work，前台只给短来源标题。网页链接必须是真实访问过的资料。页面内相对 `.md` 链接会转成阅读页；游戏媒体可写 `/wiki-files/media/<slug>/icon.png`。不使用原电脑绝对路径。

## 可折叠目录

`configs/wiki/directory_layouts/<slug>.yaml`：

```yaml
sections:
  - title: 基础总览
    items:
      - page: overview
        title: 游戏总览
  - title: 物品与制作
    items:
      - title: 物品
        default_expanded: true
        items:
          - page: items/index
            title: 物品索引
          - include_group: 物品详情
```

目录 `page` 使用相对游戏目录的路径，无 `.md` 后缀。`include_group` 动态收录 `nav_group` 匹配的页面。没有手写目录时按页面 nav_group 自动分类。引用、后台隐藏页不进入普通搜索。check_delivery 会检查目录存在性、重复条目和未挂入目录的页面。

## 结构化证据（建议）

`work/<slug>/normalized/facts.jsonl` 一行一条：`entity_id, display_name, category, field, value, unit, conditions, evidence_type, source_file, source_object, build_id, source_key`。未解字段记在 blockers，不能作为已确认数值。根据游戏特点增加字段；不要把统计对象数量与独立玩家可见类型数量混淆。

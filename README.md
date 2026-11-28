# CS75 PLUS 2021 车机桌面（WT_Launcher）二开

> 长安 CS75 PLUS 2021 款 · 梧桐车机 `S311_ICA`（Android 9）
> 原厂桌面包 `com.android.launcherWT` 的白名单 / 改名 / 图标定制，附完整安装与回滚步骤。
>
> **作者：a10463981** ｜ **公益免费，不收取任何费用，禁止倒卖**
> **仅适配固件：`S311_ICA-NIMX8-CHI-1.5R-CA-T0548-202307010024`（俗称 20230710 版）**

## 配套三个仓库

| 用途 | 仓库 |
|---|---|
| 系统包（刷到 20230710） | [cs75plus-2021-firmware](https://github.com/a10463981/cs75plus-2021-firmware) |
| root / 刷机工具 | [cs75plus-2021-root](https://github.com/a10463981/cs75plus-2021-root) |
| **换桌面（本仓库）** | cs75plus-wt-launcher-21 |

> ⚠️ 装之前先确认版本：`adb shell getprop ro.wt.version`
> 不是 `...T0548-202307010024` 就先刷系统包，否则可能黑屏。


---

## 这是什么

长安这套车机的桌面（`com.android.launcherWT`）**没有配置文件、没有数据库**，桌面上显示哪几个应用是**写死在代码里的三张表**。
所以"装了个 App 但桌面不显示"不是 bug，是设计如此。

本项目做的事：

1. **自定义白名单**：想让哪个应用上桌面，就往三张表里加一条；不想要的删掉；
2. **改显示名**：比如把系统的 `设置` 显示成 `安卓设置`、把 `工程模式` 显示成 `工程配置`；
3. **自定义图标**：用自己的 PNG 替换桌面内置图标（跟原厂同一套 136×136 风格）；
4. **排序**：白名单顺序 = 桌面顺序，可以把高频的（地图/音乐/互联）放前面，把危险的（安卓设置/工程配置）压到最后；
5. **完整安装与回滚**：只替换 `classes.dex`（新增），原厂资源与签名 `META-INF` 保持不动。

## 效果

| 桌面（改后） | 图标定制 |
|---|---|
| ![桌面](screenshots/desktop.png) | ![图标](screenshots/icons.png) |

## 适用与不适用

| 项目 | 值 |
|---|---|
| 车型 | 长安 CS75 PLUS **2021 / 2022 款一代**（非二代） |
| 车机平台 | 梧桐 `S311_ICA`，NXP i.MX8 |
| 固件 | `S311_ICA-NIMX8-CHI-1.5R-CA-T0548-202307010024`（`ro.wt.version`） |
| 桌面版本 | `com.android.launcherWT` **1.0.85.f**（versionCode 10085005） |

> ⚠️ 换固件 / 换桌面版本请勿直接刷本仓库的 APK：偏移和表结构都可能不同，先按 `docs/` 里的方法确认再动手。
> ⚠️ 20 款（`com.android.launcherWT 1.8.x`，Android 4.4.2）**不通用**，见 [a10463981/WT-Launcher-Mod](https://github.com/a10463981/WT-Launcher-Mod)。

## 快速开始

- 只想装成品：看 **[INSTALL.md](INSTALL.md)**（手动替换哪几个文件、哪几条命令、怎么回滚）
- 让 AI 帮你装：把 **[AI_INSTALL.md](AI_INSTALL.md)** 丢给任意 AI 工具（附 `AGENTS.md` 指向）
- 想自己改白名单/图标并重新打包：看 **[docs/04-构建.md](docs/04-构建.md)**，脚本在 `tools/`

## 目录

```
.
├── README.md            本文件
├── INSTALL.md           手动安装（新手照抄）
├── AI_INSTALL.md        AI 可读的安装规格（机器可执行步骤）
├── AGENTS.md            给 AI 的入口提示
├── docs/
│   ├── 01-逆向分析.md    桌面怎么工作的（三张表 / 过滤 / 图标 / 改名）
│   ├── 02-踩坑记录.md    黑屏、图标不换、密码失败等真实事故
│   ├── 03-图标与主题包.md 图标到底从哪个 APK 读
│   └── 04-构建.md        从原厂 APK 重新构建的完整流程
├── tools/
│   ├── build.py          白名单重排 + 改名 + 图标替换 + 重打包
│   └── make_icons.py     生成 136×136 图标
└── screenshots/
```

## 风险声明

- 改的是 `/system` 里的系统应用，**操作不当会黑屏甚至变砖**，务必先备份、确保能进 adb；
- 本项目只做学习和个人使用，APK 内的原厂代码与素材版权归长安/梧桐车联所有；
- 因刷机造成的任何损失由操作者自负。

## 相关项目

- [WT-Launcher-Mod](https://github.com/a10463981/WT-Launcher-Mod) —— 20 款（Android 4.4.2）同名项目，思路一致，类名/偏移不同。

## License

脚本与文档：MIT。APK 内的厂商代码与素材：版权归原厂。

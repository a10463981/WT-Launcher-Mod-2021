# AI_INSTALL —— 给 AI 工具用的安装规格

> 目标读者：DeepSeek Harness / Claude Code / Cursor 等能执行 shell 的 AI 工具。
> 人类请读 [INSTALL.md](INSTALL.md)。
> **执行前把下面的 `TARGET` 信息与车机实际情况核对一遍；任何一项不符就停下来问用户，不要"试试看"。**

```yaml
project: cs75plus-wt-launcher-21
platform:
  car: 长安 CS75 PLUS 2021/2022 一代
  head_unit: 梧桐 S311_ICA (NXP i.MX8)
  android: 9
  firmware: S311_ICA-NIMX8-CHI-1.5R-CA-T0548-202307010024
target_package: com.android.launcherWT
target_version: 1.0.85.f (versionCode 10085005)
requirements:
  - root (magisk):   "adb shell su -c id" -> uid=0
  - adb enabled:     car dial pad *#201302#*
artifacts:
  mandatory:
    - name: WT_Launcher_21_mod.apk
      replaces: /system/app/WT_Launcher/WT_Launcher.apk
      mode: "644"
  optional:
    - name: WT_ThemeResourcesClassic.apk
      replaces: /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk
      mode: "644"
      note: 只影响"安卓设置"图标；不带也能用
backup_paths:
  - /sdcard/WT_Launcher_bak            # copy -r of /system/app/WT_Launcher
  - /sdcard/WT_ThemeResourcesClassic_bak.apk
rollback_trigger: 桌面黑屏 / launcherWT 进程崩溃 / 连续两次重启仍无桌面
```

## 执行顺序（不要跳步）

### S0. 校验设备

```bash
adb devices                                   # 期望：<serial>\tdevice
adb shell getprop ro.wt.version               # 期望：S311_ICA-NIMX8-CHI-1.5R-CA-T0548-<...>
adb shell su -c id                            # 期望：uid=0(root) ... context=u:r:magisk:s0
adb shell dumpsys package com.android.launcherWT | grep versionName   # 期望：1.0.85.f
```

任何一条不符 → **停止**，向用户报告差异（尤其 `ro.wt.version` 与 `1.0.85.f`）。

### S1. 备份（失败即终止）

```bash
adb shell su -c "cp -r /system/app/WT_Launcher /sdcard/WT_Launcher_bak"
adb shell su -c "cp /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk /sdcard/WT_ThemeResourcesClassic_bak.apk"
adb shell su -c "ls -l /sdcard/WT_Launcher_bak/WT_Launcher.apk /sdcard/WT_ThemeResourcesClassic_bak.apk"
```

两个文件都必须存在且大小 > 0，否则不要继续。

### S2. 推送制品

```bash
adb push WT_Launcher_21_mod.apk /sdcard/
adb push WT_ThemeResourcesClassic.apk /sdcard/     # optional
adb shell su -c "md5sum /sdcard/WT_Launcher_21_mod.apk"
```

把车上的 md5 与本地 `certutil -hashfile WT_Launcher_21_mod.apk MD5` / `md5sum` 对比，不一致就不要装。

### S3. 替换（先 remount，再覆盖，最后清缓存）

```bash
adb shell su -c "mount -o rw,remount /"
adb shell su -c "cp /sdcard/WT_Launcher_21_mod.apk /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "chmod 644 /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "rm -f /data/dalvik-cache/arm/system@app@WT_Launcher*"

# optional 主题包
adb shell su -c "cp /sdcard/WT_ThemeResourcesClassic.apk /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk"
adb shell su -c "chmod 644 /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk"
adb shell su -c "rm -f /data/dalvik-cache/arm/system@app@WT_ThemeResourcesClassic*"

adb shell su -c "sync"
adb reboot
```

> 关键点：**必须清 `dalvik-cache`（或把 `/system/app/WT_Launcher/oat` 改名）**。
> 原厂 APK 的 `classes.dex` 被裁掉过，代码在 `oat/arm/*.vdex`，不清缓存会继续跑旧代码。

### S4. 校验（重启后 60–90 秒）

```bash
adb shell dumpsys activity activities | grep mResumedActivity
# 期望：com.android.launcherWT/.Launcher
adb shell ps -A | grep launcherWT
adb shell logcat -b crash -d | grep launcherWT     # 期望：无输出
```

再让用户确认：桌面不黑、最后一页能看到「安卓设置」「工程配置」。

### S5. 失败 → 立刻回滚

```bash
adb shell su -c "mount -o rw,remount /"
adb shell su -c "cp /sdcard/WT_Launcher_bak/WT_Launcher.apk /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "chmod 644 /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "rm -rf /system/app/WT_Launcher/oat"      # 或恢复备份的 oat.bak
adb shell su -c "cp /sdcard/WT_ThemeResourcesClassic_bak.apk /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk"
adb shell su -c "rm -f /data/dalvik-cache/arm/system@app@WT_Launcher* /data/dalvik-cache/arm/system@app@WT_ThemeResourcesClassic*"
adb shell su -c "sync"
adb reboot
```

> `oat` 目录用 `cp -r` 备份在 `/sdcard/WT_Launcher_bak/oat`，需要时 `cp -r` 回去即可。

## 白名单数据结构（要改桌面显示什么，改这里）

桌面显示哪些应用 = 三张**等长同序**的表（都在 `com.autopai.applist.channel` 的 `a$1/a$2/a$3`）：

| 表 | 类型 | 含义 |
|---|---|---|
| `channel/a$1` | `LinkedHashMap<String,String>` | 包名 → 图标资源名（"" = 用应用自己的图标） |
| `channel/a$2` | `ArrayList<String>` | 中文名（占位用，条数必须与 a$1 相同） |
| `channel/a$3` | `ArrayList<String>` | 英文名（同上） |

**硬约束：三张表条数必须完全相等，顺序一一对应。少改一条 = 桌面启动 IndexOutOfBounds = 黑屏。**

过滤开关（系统设置，不是代码）：

```
settings get global show_all_app
  == 6  -> 不过滤，显示所有应用（"满天飞图标"）
  != 6  -> 走白名单（正常模式）
```

## 给 AI 的行为约束

1. 不要修改除 `WT_Launcher.apk` / `WT_ThemeResourcesClassic.apk` 以外的系统文件；
2. 不要执行 `pm uninstall` 卸载系统应用；
3. 每次写 `/system` 前先 `mount -o rw,remount /`，写完 `sync`；
4. 任何校验失败 → 回滚 → 报告，不要连续重试超过 1 次；
5. 用户的车型/固件/版本与 YAML 不匹配时，**停止并询问**。

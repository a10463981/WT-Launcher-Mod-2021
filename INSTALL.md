# 手动安装指南（新手照做）

> 全程只需要 **电脑 + 双公头 USB 线 + 车机已 root**。
> 所有命令都在电脑的 PowerShell / CMD 里执行，`adb` 用 platform-tools 里的那份。

---

## 0. 前置条件

| 条件 | 怎么确认 |
|---|---|
| 车机已 root（Magisk） | `adb shell su -c id` 返回 `uid=0(root)` |
| 车机开了 ADB | 拨号盘输入 `*#201302#*`，屏幕弹"允许 USB 调试"→ 勾选始终允许 |
| 电脑能连上车机 | `adb devices` 能看到设备号 |

```bash
adb devices
adb shell su -c id
```

---

## 1. 先备份（**这一步不能跳**）

原厂文件都在 `/system`，一旦刷坏没有备份就只能刷整包。

```bash
# 桌面 APK + 预编译 oat（整个目录一起备）
adb shell su -c "cp -r /system/app/WT_Launcher /sdcard/WT_Launcher_bak"

# 主题资源包（图标在这里面，也要备）
adb shell su -c "cp /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk /sdcard/WT_ThemeResourcesClassic_bak.apk"

# 拉到电脑上也存一份
adb pull /sdcard/WT_Launcher_bak ./WT_Launcher_bak
adb pull /sdcard/WT_ThemeResourcesClassic_bak.apk ./
```

确认备份存在：

```bash
adb shell su -c "ls -l /sdcard/WT_Launcher_bak /sdcard/WT_ThemeResourcesClassic_bak.apk"
```

---

## 2. 下载成品

到本仓库的 **Releases** 下载：

| 文件 | 用途 | 必须 |
|---|---|---|
| `WT_Launcher_21_mod.apk` | 改好的桌面（白名单 + 改名 + 图标） | ✅ 必须 |
| `WT_ThemeResourcesClassic.apk` | 主题资源包（只改了「安卓设置」那张图标） | 可选* |

\* 不换主题包也能用，只是「安卓设置」会显示原来的蓝色 S 图标（其余图标不受影响）。

---

## 3. 装进去（4 步）

```bash
# ① 推到车机 sdcard
adb push WT_Launcher_21_mod.apk /sdcard/
adb push WT_ThemeResourcesClassic.apk /sdcard/     # 没有这个文件就跳过

# ② 挂载 /system 为可写
adb shell su -c "mount -o rw,remount /"

# ③ 覆盖 + 设置权限 + 清掉旧的预编译缓存
adb shell su -c "cp /sdcard/WT_Launcher_21_mod.apk /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "chmod 644 /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "rm -f /data/dalvik-cache/arm/system@app@WT_Launcher*"

# ④ 换图标包（可选）
adb shell su -c "cp /sdcard/WT_ThemeResourcesClassic.apk /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk"
adb shell su -c "chmod 644 /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk"
adb shell su -c "rm -f /data/dalvik-cache/arm/system@app@WT_ThemeResourcesClassic*"

# ⑤ 落盘 + 重启
adb shell su -c "sync"
adb reboot
```

> **为什么一定要删 oat / dalvik-cache**
> 原厂桌面在 `/system/app/WT_Launcher/oat/arm/` 里有预编译产物（`.odex` + `.vdex`），APK 里**没有** `classes.dex`。
> 换掉 APK 而不清缓存，系统仍然跑旧代码，改动不会生效。

### 想更保险：把旧 oat 改名而不是删

```bash
adb shell su -c "mv /system/app/WT_Launcher/oat /system/app/WT_Launcher/oat.bak"
```

这样回滚时把 `oat.bak` 改回 `oat` 就行。

---

## 4. 验证

重启后（第一次开机会重新编译，界面慢几秒是正常的）：

1. 桌面能正常显示，没有黑屏；
2. 第 1 页是「高德地图 / 腾讯地图 / QQ音乐 …」这类高频应用；
3. 最后一页能看到 **安卓设置**、**工程配置**（名字变了就说明补丁生效）；
4. 点一下应用能正常打开。

出问题先看日志：

```bash
adb logcat -b crash -d | findstr launcherWT
```

---

## 5. 回滚（一条命令级）

```bash
adb shell su -c "mount -o rw,remount /"

# 恢复桌面 APK
adb shell su -c "cp /sdcard/WT_Launcher_bak/WT_Launcher.apk /system/app/WT_Launcher/WT_Launcher.apk"
adb shell su -c "chmod 644 /system/app/WT_Launcher/WT_Launcher.apk"

# 恢复 oat（如果当初是 mv 成 oat.bak 的）
adb shell su -c "mv /system/app/WT_Launcher/oat.bak /system/app/WT_Launcher/oat"

# 恢复主题包
adb shell su -c "cp /sdcard/WT_ThemeResourcesClassic_bak.apk /system/app/WT_ThemeResourcesClassic/WT_ThemeResourcesClassic.apk"

adb shell su -c "rm -f /data/dalvik-cache/arm/system@app@WT_Launcher* /data/dalvik-cache/arm/system@app@WT_ThemeResourcesClassic*"
adb shell su -c "sync"
adb reboot
```

**黑屏/卡死急救**：车机 ADB 没断时立刻执行上面的回滚；已经重启且 adb 连不上，就只能进 recovery / 用 U 盘整包刷回去。

---

## 6. 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 黑屏、只有状态栏 | 三张表白名单长度不一致（常见） | 回滚，或按 `docs/01` 检查三表条数是否相同 |
| 图标没变 | 图标改在**主题包**里，你只换了桌面 APK | 换 `WT_ThemeResourcesClassic.apk`，见 `docs/03` |
| 换了 APK 但界面没变 | 没清 `oat` / `dalvik-cache` | 按第 3 步清缓存再重启 |
| 新装的应用不显示 | ① 不在白名单；② 桌面进程没刷新 | 加白名单；或 `adb shell su -c "am force-stop com.android.launcherWT"` 后按 Home |
| 装完某个 App 后按 Home 弹选择框 | 那个 App 声明了 HOME，抢了默认桌面 | `adb shell cmd package set-home-activity com.android.launcherWT/com.android.launcherWT.Launcher` |
| 桌面全是没图标的应用 | 系统设置 `show_all_app = 6`（全显示模式） | `adb shell settings put global show_all_app 5` 后重启桌面进程 |

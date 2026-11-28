#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WT_Launcher 21 款（com.android.launcherWT 1.0.85.f）白名单重建 + 改名 + 图标替换 + 重打包

用法:
  python build.py --base-dex WT_Launcher_std.dex --base-apk WT_Launcher.apk \
                  --order order.json --out WT_Launcher_21_mod.apk \
                  [--icons icons.json] [--rename rename.json] \
                  [--java java] [--smali-libs DIR]

order.json  : [{"pkg":"com.wt.music","icon":"launcher_icon_music","cn":"QQ音乐","en":"QQ Music"}, ...]
              顺序即桌面顺序；icon 留空表示用应用自己的图标
icons.json  : {"res/drawable-land-hdpi-v4/launcher_icon_xlink.png": "custom.png"}
rename.json : [{"pkg":"com.android.settings","name":"安卓设置"}, ...]

依赖: JDK(17) + smali/baksmali 2.5.2 + 依赖 jar（见 docs/04-构建.md）
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile

SMALI_JARS = ["smali-2.5.2.jar", "dexlib2-2.5.2.jar", "util-2.5.2.jar",
              "baksmali-2.5.2.jar", "guava-31.1-jre.jar", "jcommander-1.48.jar",
              "antlr-runtime-3.5.2.jar"]


def esc(s):
    return "".join(ch if ord(ch) < 128 else "\\u%04x" % ord(ch) for ch in s)


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        sys.stderr.write(p.stdout[-2000:] + "\n" + p.stderr[-2000:] + "\n")
        raise SystemExit("命令失败: " + " ".join(cmd[:3]) + " ...")
    return p.stdout


def rebuild_table(path, body, map_table):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    start = s.index(".method constructor <init>()V")
    end = s.index(".end method", start) + len(".end method")
    head = ("invoke-direct {p0}, Ljava/util/LinkedHashMap;-><init>()V"
            if map_table else "invoke-direct {p0}, Ljava/util/ArrayList;-><init>()V")
    regs = ".registers 3" if map_table else ".registers 2"
    method = (f".method constructor <init>()V\n    {regs}\n\n    .prologue\n"
              f"    {head}\n\n{body}\n    return-void\n.end method")
    with open(path, "w", encoding="utf-8") as f:
        f.write(s[:start] + method + s[end:])


def patch_rename(smali_root, rename):
    if not rename:
        return
    p = os.path.join(smali_root, "com", "autopai", "applist", "b", "c", "b.smali")
    OLD = ('''    :cond_ac
    invoke-virtual {p2}, Lcom/autopai/applist/b/a/a;->b()Ljava/lang/CharSequence;

    move-result-object v0

    iput-object v0, p0, Lcom/autopai/applist/b/c/b;->g:Ljava/lang/CharSequence;

    goto :goto_4e''')
    checks = "    :cond_ac\n"
    for i, item in enumerate(rename):
        checks += (f'    iget-object v0, p0, Lcom/autopai/applist/b/c/b;->k:Ljava/lang/String;\n\n'
                   f'    const-string v1, "{item["pkg"]}"\n\n'
                   '    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n'
                   '    move-result v0\n\n'
                   f'    if-eqz v0, :cond_l{i}\n\n'
                   f'    const-string v0, "{esc(item["name"])}"\n\n'
                   '    iput-object v0, p0, Lcom/autopai/applist/b/c/b;->g:Ljava/lang/CharSequence;\n\n'
                   '    goto :goto_4e\n\n'
                   f'    :cond_l{i}\n')
    NEW = (checks +
           '    invoke-virtual {p2}, Lcom/autopai/applist/b/a/a;->b()Ljava/lang/CharSequence;\n\n'
           '    move-result-object v0\n\n'
           '    iput-object v0, p0, Lcom/autopai/applist/b/c/b;->g:Ljava/lang/CharSequence;\n\n'
           '    goto :goto_4e')
    s = open(p, encoding="utf-8").read()
    if OLD not in s:
        print("! 改名补丁未命中（版本可能不同），跳过")
        return
    open(p, "w", encoding="utf-8").write(s.replace(OLD, NEW, 1))
    print("改名补丁 OK:", ", ".join(i["pkg"] for i in rename))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-dex", required=True, help="原厂标准 dex（cdex 转换后）")
    ap.add_argument("--base-apk", required=True, help="原厂 WT_Launcher.apk")
    ap.add_argument("--order", required=True, help="白名单顺序 json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--icons", help="图标替换 json")
    ap.add_argument("--rename", help="改名 json")
    ap.add_argument("--java", default="java")
    ap.add_argument("--smali-libs", default=".", help="smali 依赖 jar 所在目录")
    ap.add_argument("--work", default="_build")
    args = ap.parse_args()

    cp = ";".join(os.path.join(args.smali_libs, j) for j in SMALI_JARS)
    order = json.load(open(args.order, encoding="utf-8"))
    if os.path.isdir(args.work):
        shutil.rmtree(args.work)
    smali = os.path.join(args.work, "smali")
    os.makedirs(args.work)

    run([args.java, "-cp", cp, "org.jf.baksmali.Main", "d", args.base_dex, "-o", smali])
    print("反编译完成:", sum(len(f) for _, _, f in os.walk(smali)), "个文件")

    ch = os.path.join(smali, "com", "autopai", "applist", "channel")
    b1 = "".join(
        f'    const-string v0, "{p["pkg"]}"\n'
        f'    const-string v1, "{p.get("icon","")}"\n'
        '    invoke-virtual {p0, v0, v1}, Lcom/autopai/applist/channel/a$1;->put('
        'Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;\n\n' for p in order)
    b2 = "".join(
        f'    const-string v0, "{esc(p.get("cn") or p["pkg"])}"\n'
        '    invoke-virtual {p0, v0}, Lcom/autopai/applist/channel/a$2;->add('
        'Ljava/lang/Object;)Z\n\n' for p in order)
    b3 = "".join(
        f'    const-string v0, "{esc(p.get("en") or p.get("cn") or p["pkg"])}"\n'
        '    invoke-virtual {p0, v0}, Lcom/autopai/applist/channel/a$3;->add('
        'Ljava/lang/Object;)Z\n\n' for p in order)

    rebuild_table(os.path.join(ch, "a$1.smali"), b1, True)
    rebuild_table(os.path.join(ch, "a$2.smali"), b2, False)
    rebuild_table(os.path.join(ch, "a$3.smali"), b3, False)
    print("白名单重建完成:", len(order), "条（三表同步）")

    if args.rename:
        patch_rename(smali, json.load(open(args.rename, encoding="utf-8")))

    new_dex = os.path.join(args.work, "classes.dex")
    run([args.java, "-cp", cp, "org.jf.smali.Main", "a", smali, "-o", new_dex])
    print("dex:", os.path.getsize(new_dex), "字节")

    icons = {}
    if args.icons:
        for target, src in json.load(open(args.icons, encoding="utf-8")).items():
            icons[target] = open(src, "rb").read()

    with zipfile.ZipFile(args.base_apk) as zi, zipfile.ZipFile(args.out, "w") as zo:
        for it in zi.infolist():
            data = icons.get(it.filename, zi.read(it.filename))
            ni = zipfile.ZipInfo(it.filename, it.date_time)
            ni.compress_type = it.compress_type
            ni.external_attr = it.external_attr
            zo.writestr(ni, data)
        ni = zipfile.ZipInfo("classes.dex", (2026, 1, 1, 0, 0, 0))
        ni.compress_type = zipfile.ZIP_DEFLATED
        zo.writestr(ni, open(new_dex, "rb").read())
    print("输出:", args.out, os.path.getsize(args.out), "字节（替换图标 %d 个）" % len(icons))


if __name__ == "__main__":
    main()

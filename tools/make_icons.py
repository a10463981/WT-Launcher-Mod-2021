#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""桌面图标工具：把任意素材做成两种原厂常用风格（136×136，透明底）

风格 A（原厂浅蓝）：图形整体染成浅蓝渐变，无底板 —— 和 `系统升级/语音设置` 那批一致
风格 B（ES 蓝底）：蓝底圆角方块 + 白色图形

用法:
  python make_icons.py factory  input.png output.png [--size 118]
  python make_icons.py square   input.png output.png [--size 92]
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw

S = 136
PALE_DARK = (148, 190, 226)    # 暗部
PALE_LIGHT = (228, 244, 253)   # 亮部
BLUE_TOP = (74, 155, 247)
BLUE_BOT = (26, 105, 224)


def _fit(img, px):
    s = px / max(img.size)
    return img.resize((max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s))), Image.LANCZOS)


def _center(art, px, bg=None):
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0)) if bg is None else bg
    a = _fit(art, px)
    canvas.paste(a, ((S - a.size[0]) // 2, (S - a.size[1]) // 2), a)
    return canvas


def factory(src, dst, px=118):
    """风格 A：按亮度映射成浅蓝（保留内部明暗层次）"""
    art = Image.open(src).convert("RGBA")
    arr = np.array(art).astype(np.float32)
    rgb, alpha = arr[..., :3], arr[..., 3]
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    dark, light = np.array(PALE_DARK, np.float32), np.array(PALE_LIGHT, np.float32)
    tint = dark[None, None, :] + (light - dark)[None, None, :] * lum[..., None]
    art = Image.fromarray(np.dstack([tint, alpha]).astype(np.uint8), "RGBA")
    _center(art.crop(art.getbbox()), px).save(dst)


def _rounded_blue():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    grad = Image.new("RGBA", (S, S))
    d = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / (S - 1)
        d.line([(0, y), (S, y)],
               fill=tuple(int(BLUE_TOP[i] + (BLUE_BOT[i] - BLUE_TOP[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=30, fill=255)
    img.paste(grad, (0, 0), mask)
    return img


def square(src, dst, px=92):
    """风格 B：蓝底 + 白色图形"""
    art = Image.open(src).convert("RGBA")
    arr = np.array(art)
    alpha = arr[..., 3]
    white = Image.fromarray(np.dstack([np.full(alpha.shape, 255, np.uint8)] * 3 + [alpha]), "RGBA")
    _center(white.crop(white.getbbox()), px, _rounded_blue()).save(dst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("style", choices=["factory", "square"])
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--size", type=int)
    a = ap.parse_args()
    if a.style == "factory":
        factory(a.src, a.dst, a.size or 118)
    else:
        square(a.src, a.dst, a.size or 92)
    print("saved", a.dst)

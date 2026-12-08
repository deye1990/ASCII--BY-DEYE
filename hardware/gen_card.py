# -*- coding: utf-8 -*-
"""撒食卡片外壳（104 × 76 × 12 mm）—— 正面 2.7" 墨水屏

一张白色卡片，正面嵌 2.7 寸 264×176 电子墨水屏（显示 FISH FOOD / 鱼的动画），
屏下方留 24 mm 操作带：指示灯、按键；右侧拨动开关；底边两个 Type-C（烧录 / 充电）；
内部卧放 402030 锂电、ESP32-C3 SuperMini、TP4056 与 LIS3DSH 加速度模块。

零件：card_body（正面壳）、card_lid（底盖）
坐标：X ±52，Y ±38，Z 0（底面）→ 12（正面）
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import voxel as V  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
V.set_grid(-56.0, 56.0, -42.0, 42.0, -0.6, 13.5, 0.4)

# ---------------- 外形 ----------------
X0, X1 = -52.0, 52.0
Y0, Y1 = -38.0, 38.0
ZT = 12.0          # 正面
ZB = 1.4           # 内腔底面（底盖顶面）
WALL = 1.6
R_OUT = 10.0
SLAB0 = 8.3        # 前板下表面
PLATE = 9.5        # 屏幕沉槽底面（前板厚 1.2）
IX0, IX1 = X0 + WALL, X1 - WALL      # ±50.4
IY0, IY1 = Y0 + WALL, Y1 - WALL      # ±36.4

# ---------------- 2.7" 墨水屏（264×176，裸屏 70.42×45.8，带板 73.5×47） ----------------
EPD_W, EPD_H, EPD_T = 73.5, 47.0, 2.1
EPD_CX, EPD_CY = 0.0, 10.0
POCKET_W, POCKET_H = EPD_W + 0.9, EPD_H + 1.0     # 74.4 × 48.0
FPC_X, FPC_Y0, FPC_Y1 = 14.0, -14.2, -11.0        # 排线过槽

# ---------------- 内部器件 ----------------
BAT = (-44.0, -4.0, -10.0, 10.0, 4.4)             # 402030：40 × 20 × 3（藏在屏后）
C3 = (-42.0, -19.5, -36.4, -18.4)                 # ESP32-C3 SuperMini，USB 端贴左侧口
CHG = (6.5, 33.0, -36.4, -18.9)                   # TP4056，Type-C 端贴右侧口
IMU = (2.0, 30.0, -8.0, 4.8)                      # LIS3DSH 蓝板 28 × 12.8

LED_XY = (-40.0, -30.0)
BTN_XY = (40.0, -30.0)
SW_Y0, SW_Y1, SW_Z0, SW_Z1 = -12.0, -7.0, 3.5, 5.9  # 右壁拨动开关 SS-12D00
USB1 = (-42.0, -33.0)      # 左口（C3 烧录）
USB2 = (33.0, 42.0)        # 右口（TP4056 充电）
USB_Z0, USB_Z1 = 1.4, 4.6


def build_body():
    g = V.new_grid()
    V.prism(g, V.rrect2d(X0, X1, Y0, Y1, R_OUT), ZB, ZT)
    # 内腔
    V.prism(g, V.rrect2d(IX0, IX1, IY0, IY1, 8.4), ZB - 0.2, SLAB0 + 0.1, val=False)

    # 屏幕沉槽（从正面挖 2.5，留 1.2 mm 底）
    V.box(g, EPD_CX - POCKET_W / 2, EPD_CX + POCKET_W / 2,
          EPD_CY - POCKET_H / 2, EPD_CY + POCKET_H / 2, PLATE, ZT + 0.2, val=False)
    # 排线过槽
    V.box(g, -FPC_X, FPC_X, FPC_Y0, FPC_Y1, SLAB0 - 0.1, PLATE + 0.2, val=False)

    # 四周 0.4 倒角
    V.prism(g, ~V.rrect2d(X0 + 0.4, X1 - 0.4, Y0 + 0.4, Y1 - 0.4, R_OUT - 0.4), ZT - 0.4, ZT + 0.2, val=False)

    # 四角 M2 螺丝柱
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 46.0, sy * 30.0
            V.cyl_z(g, cx, cy, 1.7, ZB, SLAB0 + 0.1)
            V.cyl_z(g, cx, cy, 0.75, ZB - 0.2, 4.9, val=False)

    # 指示灯 Ø3
    V.cyl_z(g, LED_XY[0], LED_XY[1], 1.5, SLAB0 - 0.1, ZT + 0.2, val=False)
    # 按钮 Ø4.2 + 开关体让位
    V.cyl_z(g, BTN_XY[0], BTN_XY[1], 2.1, PLATE, ZT + 0.2, val=False)
    V.box(g, BTN_XY[0] - 3.5, BTN_XY[0] + 3.5, BTN_XY[1] - 3.5, BTN_XY[1] + 3.5, 4.6, PLATE + 0.1, val=False)

    # 右壁电源开关槽
    V.box(g, IX1 - 0.6, X1 + 0.6, SW_Y0, SW_Y1, SW_Z0, SW_Z1, val=False)

    # 底边两个 Type-C 口
    V.box(g, USB1[0], USB1[1], Y0 - 1.0, Y0 + WALL, USB_Z0, USB_Z1, val=False)
    V.box(g, USB2[0], USB2[1], Y0 - 1.0, Y0 + WALL, USB_Z0, USB_Z1, val=False)

    # 电池两条挡筋
    for yy in (-10.0, 10.0):
        V.box(g, BAT[0] - 0.5, BAT[1] + 0.5, yy - 0.6, yy + 0.6, ZB, ZB + 3.2)
    return g


def build_lid():
    g = V.new_grid()
    V.prism(g, V.rrect2d(X0, X1, Y0, Y1, R_OUT), 0.0, ZB)
    V.prism(g, ~V.rrect2d(X0 + 0.4, X1 - 0.4, Y0 + 0.4, Y1 - 0.4, R_OUT - 0.4), -0.2, 0.4, val=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 46.0, sy * 30.0
            V.cyl_z(g, cx, cy, 1.1, -0.2, ZB + 0.2, val=False)
            V.cyl_z(g, cx, cy, 2.15, -0.2, 0.9, val=False)
    # IMU 沉槽（贴底层，保证刚性）
    V.box(g, IMU[0] - 0.2, IMU[1] + 0.2, IMU[2] - 0.2, IMU[3] + 0.2, 0.5, ZB + 0.2, val=False)
    # 走线让位
    V.box(g, -12.0, 2.0, -30.0, -28.0, -0.2, ZB + 0.2, val=False)
    return g


def main():
    body, lid = build_body(), build_lid()
    mat = np.zeros((V.NX, V.NY, V.NZ), np.int8)
    mat[body] = 1
    mat[lid] = 2

    # 渲染用：把墨水屏可视区（57.3 × 38.2）画成深色面板（不进 STL）
    scr = V.new_grid()
    V.box(scr, EPD_CX - 28.65, EPD_CX + 28.65,
          EPD_CY - 19.1, EPD_CY + 19.1, PLATE, PLATE + 2.0)
    mat[scr] = 4

    for nm, m in (("card_body", body), ("card_lid", lid)):
        tris = V.mesh(m)
        n, vol = V.write_stl(tris, os.path.join(OUT, nm + ".stl"), nm)
        print("%-10s 三角形 %6d  体积 %8.1f mm3 (约 %.1f g PLA)" % (nm, n, vol, vol / 1000 * 1.24))

    V.render(mat, os.path.join(OUT, "card_a.png"), (40, -175, 120), (0, 0, 6), res=(720, 500))
    V.render(mat, os.path.join(OUT, "card_b.png"), (-120, -120, 105), (0, 0, 6), res=(700, 520))
    V.render(mat, os.path.join(OUT, "card_c.png"), (240, -55, 45), (0, -4, 6), res=(700, 460))
    V.render(mat, os.path.join(OUT, "card_d.png"), (-60, 170, 95), (0, 0, 6), res=(700, 520))
    print("done ->", OUT)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""鱼缸摆件外壳（78 × 78 × 96 mm）

方体底座 + 顶部 25.4 mm 分光棱镜笼，正面 1.3" TFT 斜屏，背面电源开关，
内部卧放 18650 + 充电宝模块，四周进出风槽做被动烟囱，底盖预留 4010 风扇位。

零件：body（主体）、top（顶板 + 棱镜笼）、lid（底盖）
坐标：X/Y ±39，Z 0（脚底）→ 96（压环顶）
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import voxel as V  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
V.set_grid(-40.0, 40.0, -40.0, 40.0, -0.5, 96.0, 0.4)

# ---------------- 参数 ----------------
W = 78.0
D = 78.0
FX0, FX1 = -W / 2, W / 2
FY0, FY1 = -D / 2, D / 2
R_OUT = 6.0
WALL = 2.4
Z_FOOT0, Z_FOOT1 = 0.0, 10.0
Z_BODY0, Z_BODY1 = 10.0, 58.0
Z_LID0, Z_LID1 = 10.0, 12.4
Z_TOP0, Z_TOP1 = 58.0, 63.0
IN = FX1 - WALL          # 内腔半宽 36.6
Z_IN0 = Z_LID1           # 12.4

TFT_W, TFT_H, TFT_T = 36.6, 28.6, 3.2

CUBE = 25.4
CAGE_IN = 26.6
CAGE_BOT = Z_TOP1        # 63
CUBE_Z = CAGE_BOT + 3.0  # 66
CAGE_TOP = 93.0
RING_TOP = 96.0

PILLAR_C = 33.2
PILOT_R = 1.35
SCREW_R = 1.75


# ---------------- 主体 ----------------
def build_body():
    g = V.new_grid()
    V.prism(g, V.rrect2d(FX0, FX1, FY0, FY1, R_OUT), Z_BODY0, Z_BODY1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m = V.rrect2d(sx * 27 - 5, sx * 27 + 5, sy * 27 - 5, sy * 27 + 5, 3.0)
            V.prism(g, m, Z_FOOT0, Z_FOOT1 + 0.01)
    V.prism(g, V.rrect2d(-IN, IN, -IN, IN, R_OUT - WALL), Z_BODY0 - 0.1, Z_BODY1 + 0.1, val=False)

    # 四角立柱
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 29.6, sx * (IN + 0.2)))
            y0, y1 = sorted((sy * 29.6, sy * (IN + 0.2)))
            V.box(g, x0, x1, y0, y1, Z_IN0 - 0.1, Z_BODY1)

    # 18650 电池挡筋
    for yy in (5.0, 26.2):
        V.box(g, -IN, IN, yy - 1.2, yy + 1.2, Z_IN0 - 0.1, Z_IN0 + 17.0)

    # 螺丝孔（底盖 / 顶板）
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.cyl_z(g, sx * PILLAR_C, sy * PILLAR_C, PILOT_R, Z_BODY0 - 0.1, Z_IN0 + 9.0, val=False)
            V.cyl_z(g, sx * PILLAR_C, sy * PILLAR_C, PILOT_R, Z_BODY1 - 10.5, Z_BODY1 + 0.1, val=False)

    # 左壁 USB-C（给 S3 烧录）
    V.box(g, FX0 - 1, -IN + 0.6, -27.6, -18.4, Z_IN0 + 0.6, Z_IN0 + 4.4, val=False)
    # 右壁 USB-C（给充电模块）
    V.box(g, IN - 0.6, FX1 + 1, -24.0, -14.0, Z_IN0 + 0.6, Z_IN0 + 6.1, val=False)
    # 后壁船型开关（KCD1-11，15 × 10.5）
    V.box(g, 10.0, 25.0, IN - 1.0, FY1 + 0.6, 30.0, 40.5, val=False)

    # 下部进风槽
    for yy in (-32, -12, -2, 8):
        V.rslot(g, FX0 + WALL / 2, yy, 4.0, 3.6, 1.7, Z_IN0 + 1.0, Z_IN0 + 19.0, val=False)
        V.rslot(g, -FX0 - WALL / 2, yy, 4.0, 3.6, 1.7, Z_IN0 + 1.0, Z_IN0 + 19.0, val=False)
    for xx in (-32, -22, -12, -2, 8):
        V.rslot(g, xx, FY0 + WALL / 2, 3.6, 4.0, 1.7, Z_IN0 + 1.0, Z_IN0 + 19.0, val=False)
        V.rslot(g, xx, -FY0 - WALL / 2, 3.6, 4.0, 1.7, Z_IN0 + 1.0, Z_IN0 + 19.0, val=False)
    # 上部出风槽
    for yy in (-33, -22, -11, 0, 11, 22, 33):
        V.rslot(g, FX0 + WALL / 2, yy, 4.0, 3.6, 1.7, Z_BODY1 - 15.0, Z_BODY1 - 3.0, val=False)
        V.rslot(g, -FX0 - WALL / 2, yy, 4.0, 3.6, 1.7, Z_BODY1 - 15.0, Z_BODY1 - 3.0, val=False)
    for xx in (-30, -20, -10, 0, 10, 20, 30):
        V.rslot(g, xx, FY0 + WALL / 2, 3.6, 4.0, 1.7, Z_BODY1 - 15.0, Z_BODY1 - 3.0, val=False)
        V.rslot(g, xx, -FY0 - WALL / 2, 3.6, 4.0, 1.7, Z_BODY1 - 15.0, Z_BODY1 - 3.0, val=False)
    return g


# ---------------- 顶板 + 棱镜笼 ----------------
def build_top():
    g = V.new_grid()
    V.prism(g, V.rrect2d(FX0, FX1, FY0, FY1, R_OUT), Z_TOP0, Z_TOP1)
    V.box(g, -TFT_W / 2, TFT_W / 2, -TFT_H / 2, TFT_H / 2, Z_TOP1 - TFT_T, Z_TOP1 + 0.1, val=False)
    V.box(g, -9.6, 9.6, TFT_H / 2 - 2.6, TFT_H / 2 + 0.2, Z_TOP0 - 1, Z_TOP1 - TFT_T + 0.4, val=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.cyl_z(g, sx * PILLAR_C, sy * PILLAR_C, SCREW_R, Z_TOP0 - 0.1, Z_TOP1 + 0.1, val=False)
    # 笼：四根立柱 + 托脚 + 顶部压环
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 12.3, sx * 17.3))
            y0, y1 = sorted((sy * 12.3, sy * 17.3))
            V.box(g, x0, x1, y0, y1, CAGE_BOT - 0.1, CAGE_TOP)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 8.0, sx * 12.4))
            y0, y1 = sorted((sy * 8.0, sy * 12.4))
            V.box(g, x0, x1, y0, y1, CAGE_BOT - 0.1, CUBE_Z + 0.1)
    ring = V.rrect2d(-16, 16, -16, 16, 3.0)
    hold = V.rrect2d(-CAGE_IN / 2 - 0.1, CAGE_IN / 2 + 0.1, -CAGE_IN / 2 - 0.1, CAGE_IN / 2 + 0.1, 2.0)
    V.prism(g, ring & ~hold, CAGE_TOP, RING_TOP)
    return g


# ---------------- 底盖 ----------------
def build_lid():
    g = V.new_grid()
    V.prism(g, V.rrect2d(-IN, IN, -IN, IN, R_OUT - WALL), Z_LID0, Z_LID1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.cyl_z(g, sx * PILLAR_C, sy * PILLAR_C, SCREW_R, Z_LID0 - 0.1, Z_LID1 + 0.1, val=False)
    for xx in (-22, 0, 22):
        V.rslot(g, xx, 31.0, 16, 4, 2.0, Z_LID0 - 0.1, Z_LID1 + 0.1, val=False)
    for xx in (-30, 30):
        V.rslot(g, xx, -31.0, 9, 4, 2.0, Z_LID0 - 0.1, Z_LID1 + 0.1, val=False)
    V.cyl_z(g, 0, -16, 16.0, Z_LID0 - 0.1, Z_LID1 + 0.1, val=False)   # 4010 风扇位
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.cyl_z(g, sx * 16, -16 + sy * 16, 1.6, Z_LID0 - 0.1, Z_LID1 + 0.1, val=False)
    return g


def main():
    body, top, lid = build_body(), build_top(), build_lid()
    mat = np.zeros((V.NX, V.NY, V.NZ), np.int8)
    mat[body] = 1
    mat[top] = 2
    mat[lid] = 3

    for name, g in (("body", body), ("top", top), ("lid", lid)):
        tris = V.mesh(g)
        n, vol = V.write_stl(tris, os.path.join(OUT, "%s.stl" % name), name)
        print("%-5s 三角形 %6d  体积 %8.1f mm3 (约 %.1f g PLA)" % (name, n, vol, vol / 1000 * 1.24))

    V.render(mat, os.path.join(OUT, "view_a.png"), (155, -180, 140), (0, 0, 46), res=(600, 600))
    V.render(mat, os.path.join(OUT, "view_b.png"), (-165, -155, 75), (0, 0, 50), res=(600, 600))
    cut = mat.copy()
    cut[:, V.ys < -0.5, :] = 0
    V.render(cut, os.path.join(OUT, "view_cut.png"), (120, -235, 135), (0, 0, 42), res=(640, 640))
    V.render(mat, os.path.join(OUT, "view_top.png"), (60, -150, 245), (0, 0, 45), res=(600, 600))
    print("done ->", OUT)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""voxel.py —— 体素建模引擎（纯 numpy）

体素 CSG（布尔盒 / 圆角矩形棱柱 / 圆柱）→ 贪心矩形合并 → 二进制 STL，
外加一个体素光线步进渲染器用来出预览图。

用法：
    import voxel as V
    V.set_grid(-50, 50, -40, 40, -0.6, 12.0, h=0.4)
    g = V.new_grid()
    V.box(g, -20, 20, -10, 10, 2, 5, val=False)
    tris = V.mesh(g)
    V.write_stl(tris, "part.stl", "part")
    V.render(mat, "view.png", eye=(120, -180, 130), target=(0, 0, 30))
"""
import struct
import math
import numpy as np

# ---------------- 网格状态（set_grid 会改写这些全局量） ----------------
H = 0.4
XMIN, YMIN, ZMIN = -40.0, -40.0, -0.5
XMAX, YMAX, ZMAX = 40.0, 40.0, 96.0
NX = int(round((XMAX - XMIN) / H))
NY = int(round((YMAX - YMIN) / H))
NZ = int(round((ZMAX - ZMIN) / H))
xs = XMIN + (np.arange(NX) + 0.5) * H
ys = YMIN + (np.arange(NY) + 0.5) * H
zs = ZMIN + (np.arange(NZ) + 0.5) * H
X2, Y2 = np.meshgrid(xs, ys, indexing="ij")


def set_grid(xmin, xmax, ymin, ymax, zmin, zmax, h=0.4):
    """重设体素网格，返回 (NX, NY, NZ)"""
    global H, XMIN, XMAX, YMIN, YMAX, ZMIN, ZMAX, NX, NY, NZ, xs, ys, zs, X2, Y2
    H = h
    XMIN, XMAX, YMIN, YMAX, ZMIN, ZMAX = xmin, xmax, ymin, ymax, zmin, zmax
    NX = int(round((XMAX - XMIN) / H))
    NY = int(round((YMAX - YMIN) / H))
    NZ = int(round((ZMAX - ZMIN) / H))
    xs = XMIN + (np.arange(NX) + 0.5) * H
    ys = YMIN + (np.arange(NY) + 0.5) * H
    zs = ZMIN + (np.arange(NZ) + 0.5) * H
    X2, Y2 = np.meshgrid(xs, ys, indexing="ij")
    return NX, NY, NZ


# ---------------- 基础图元 ----------------
def new_grid():
    return np.zeros((NX, NY, NZ), dtype=bool)


def sl(a, b, lo, hi, n):
    i0 = max(0, int(round((a - lo) / H)))
    i1 = min(n, int(round((b - lo) / H)))
    return slice(i0, i1)


def box(g, x0, x1, y0, y1, z0, z1, val=True):
    sx = sl(x0, x1, XMIN, XMAX, NX)
    sy = sl(y0, y1, YMIN, YMAX, NY)
    sz = sl(z0, z1, ZMIN, ZMAX, NZ)
    if val:
        g[sx, sy, sz] = True
    else:
        g[sx, sy, sz] = False


def rrect2d(x0, x1, y0, y1, r):
    """XY 平面圆角矩形掩膜"""
    r = min(r, (x1 - x0) / 2 - 1e-6, (y1 - y0) / 2 - 1e-6)
    cx = np.clip(X2, x0 + r, x1 - r)
    cy = np.clip(Y2, y0 + r, y1 - r)
    if r <= 1e-9:
        return (X2 >= x0) & (X2 <= x1) & (Y2 >= y0) & (Y2 <= y1)
    return (np.hypot(X2 - cx, Y2 - cy) - r) <= 0


def prism(g, mask2d, z0, z1, val=True):
    sz = sl(z0, z1, ZMIN, ZMAX, NZ)
    if val:
        g[:, :, sz] |= mask2d[:, :, None]
    else:
        g[:, :, sz] &= ~mask2d[:, :, None]


def cyl_z(g, cx, cy, r, z0, z1, val=True):
    m = ((X2 - cx) ** 2 + (Y2 - cy) ** 2) <= r * r
    prism(g, m, z0, z1, val)


def rslot(g, cx, cy, w, h, r, z0, z1, val=True):
    """圆角矩形槽，沿 Z 拉伸；w 沿 X，h 沿 Y（侧壁开槽时注意别写反）"""
    m = rrect2d(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, r)
    prism(g, m, z0, z1, val)


# ---------------- 贪心网格化 ----------------
def greedy_rects(m):
    """把布尔掩膜拆成尽量少的矩形 (i0, i1, j0, j1)"""
    Hh, Ww = m.shape
    used = m.copy()
    out = []
    for j in range(Hh):
        row = used[j]
        if not row.any():
            continue
        d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts = np.flatnonzero(d == 1)
        ends = np.flatnonzero(d == -1)
        for i, i2 in zip(starts, ends):
            j2 = j + 1
            while j2 < Hh and used[j2, i:i2].all():
                j2 += 1
            out.append((int(i), int(i2), int(j), int(j2)))
            used[j:j2, i:i2] = False
    return out


def mesh(g):
    """体素网格 → 三角形列表 [(p0, p1, p2), ...]"""
    tris = []
    for ax in range(3):
        o = np.moveaxis(g, ax, 0)
        n = o.shape[0]
        for k in range(n - 1):
            a = o[k]
            b = o[k + 1]
            for sign, mask in ((+1, a & ~b), (-1, ~a & b)):
                if not mask.any():
                    continue
                if ax == 0:
                    pos = XMIN + (k + 1) * H
                elif ax == 1:
                    pos = YMIN + (k + 1) * H
                else:
                    pos = ZMIN + (k + 1) * H
                for (i0, i1, j0, j1) in greedy_rects(mask):
                    if ax == 0:      # 平面 X
                        u0, u1 = YMIN + i0 * H, YMIN + i1 * H
                        v0, v1 = ZMIN + j0 * H, ZMIN + j1 * H
                        pts = [(pos, u0, v0), (pos, u1, v0), (pos, u1, v1), (pos, u0, v1)]
                        nrm = (sign, 0, 0)
                    elif ax == 1:    # 平面 Y
                        u0, u1 = XMIN + i0 * H, XMIN + i1 * H
                        v0, v1 = ZMIN + j0 * H, ZMIN + j1 * H
                        pts = [(u0, pos, v0), (u1, pos, v0), (u1, pos, v1), (u0, pos, v1)]
                        nrm = (0, sign, 0)
                    else:            # 平面 Z
                        u0, u1 = XMIN + i0 * H, XMIN + i1 * H
                        v0, v1 = YMIN + j0 * H, YMIN + j1 * H
                        pts = [(u0, v0, pos), (u1, v0, pos), (u1, v1, pos), (u0, v1, pos)]
                        nrm = (0, 0, sign)
                    a1 = np.subtract(pts[1], pts[0])
                    a2 = np.subtract(pts[2], pts[0])
                    if np.dot(np.cross(a1, a2), nrm) < 0:
                        pts = [pts[0], pts[3], pts[2], pts[1]]
                    tris.append((pts[0], pts[1], pts[2]))
                    tris.append((pts[0], pts[2], pts[3]))
    return tris


def write_stl(tris, path, name="part"):
    """写二进制 STL，返回 (三角形数, 体积 mm³)"""
    with open(path, "wb") as f:
        hdr = ("%s generated" % name).encode()[:80].ljust(80, b" ")
        f.write(hdr)
        f.write(struct.pack("<I", len(tris)))
        for t in tris:
            p0, p1, p2 = [np.array(v, float) for v in t]
            nrm = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(nrm)
            nrm = nrm / ln if ln > 0 else nrm
            f.write(struct.pack("<3f", *nrm))
            f.write(struct.pack("<9f", *p0, *p1, *p2))
            f.write(struct.pack("<H", 0))
    vol = abs(sum(np.dot(t[0], np.cross(t[1], t[2])) / 6.0 for t in tris))
    return len(tris), vol


def volume_cm3(g):
    return float(g.sum()) * H ** 3 / 1000.0


# ---------------- 渲染 ----------------
def render(mat, path, eye, target, res=(560, 560), fov=32.0, up=(0, 0, 1), step=0.18):
    """体素光线步进：mat 为 int8 材料网格（0 = 空），1..3 为浅色件，4 = 深色屏"""
    Wp, Hp = res
    eye = np.array(eye, float)
    target = np.array(target, float)
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up)
    right /= np.linalg.norm(right)
    trueup = np.cross(right, fwd)
    aspect = Wp / Hp
    fx = np.linspace(-1, 1, Wp) * math.tan(math.radians(fov) / 2) * aspect
    fy = np.linspace(1, -1, Hp) * math.tan(math.radians(fov) / 2)
    FX, FY = np.meshgrid(fx, fy, indexing="xy")
    D = fwd[None, None, :] + FX[:, :, None] * right[None, None, :] + FY[:, :, None] * trueup[None, None, :]
    D /= np.linalg.norm(D, axis=2, keepdims=True)

    tmax = 320.0
    hit_t = np.full((Hp, Wp), 1e9)
    hit_m = np.zeros((Hp, Wp), np.int8)
    solid = mat > 0
    for t in np.arange(0.0, tmax, step):
        P = eye[None, None, :] + D * t
        ix = np.floor((P[:, :, 0] - XMIN) / H).astype(np.int32)
        iy = np.floor((P[:, :, 1] - YMIN) / H).astype(np.int32)
        iz = np.floor((P[:, :, 2] - ZMIN) / H).astype(np.int32)
        ok = (ix >= 0) & (ix < NX) & (iy >= 0) & (iy < NY) & (iz >= 0) & (iz < NZ)
        newhit = np.zeros((Hp, Wp), bool)
        newhit[ok] = solid[ix[ok], iy[ok], iz[ok]]
        newhit &= (hit_t > 1e8)
        if newhit.any():
            hit_t[newhit] = t
            hit_m[newhit] = mat[ix[newhit], iy[newhit], iz[newhit]]
        if (hit_t < 1e8).all():
            break

    img = np.zeros((Hp, Wp, 3), float)
    img[:] = np.array([0.07, 0.08, 0.10])
    bg = np.linspace(0.16, 0.06, Hp)[:, None]
    img[:, :, 0] += bg * 0.9
    img[:, :, 1] += bg * 1.0
    img[:, :, 2] += bg * 1.15

    light = np.array([0.45, -0.75, 0.55]); light /= np.linalg.norm(light)
    light2 = np.array([-0.6, -0.3, 0.35]); light2 /= np.linalg.norm(light2)
    colors = {1: np.array([0.86, 0.87, 0.90]),
              2: np.array([0.93, 0.94, 0.96]),
              3: np.array([0.78, 0.80, 0.84]),
              4: np.array([0.10, 0.11, 0.13])}

    m = hit_m > 0
    if m.any():
        tt = np.where(hit_t < 1e8, hit_t, 0.0)
        P = eye[None, None, :] + D * tt[:, :, None]
        ix = np.clip(np.floor((P[:, :, 0] - XMIN) / H).astype(np.int32), 0, NX - 1)
        iy = np.clip(np.floor((P[:, :, 1] - YMIN) / H).astype(np.int32), 0, NY - 1)
        iz = np.clip(np.floor((P[:, :, 2] - ZMIN) / H).astype(np.int32), 0, NZ - 1)
        nrm = np.zeros((Hp, Wp, 3))
        for d in ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)):
            jx = np.clip(ix + d[0], 0, NX - 1)
            jy = np.clip(iy + d[1], 0, NY - 1)
            jz = np.clip(iz + d[2], 0, NZ - 1)
            nrm[~solid[jx, jy, jz]] += np.array(d, float)
        ln = np.linalg.norm(nrm, axis=2, keepdims=True)
        nrm = nrm / np.maximum(ln, 1e-9)
        ndl = np.clip((nrm * light).sum(axis=2), 0, 1)
        ndl2 = np.clip((nrm * light2).sum(axis=2), 0, 1)
        col = np.zeros((Hp, Wp, 3))
        for k, c in colors.items():
            sel = hit_m == k
            if sel.any():
                col[sel] = c
        img = np.where(m[:, :, None], col * (0.28 + 0.66 * ndl + 0.16 * ndl2)[:, :, None], img)
        rim = np.clip(1 - np.abs((nrm * D).sum(axis=2)), 0, 1) ** 3
        img = np.where(m[:, :, None], np.clip(img + rim[:, :, None] * 0.10, 0, 1), img)

    from PIL import Image
    arr = (np.clip(img, 0, 1) ** (1 / 1.9) * 255).astype(np.uint8)
    Image.fromarray(arr).save(path)
    return path

"""Render whole-body clay views and superimpose silhouettes on P41 references."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

BASE = "/home/riju279/.hermes/cache/scratch/gnm-research"
RC = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/compare/refcrops"
BG = np.array([150.0, 150.0, 150.0])
RES = 900

d = np.load(BASE + "/whole_visual.npz")
V = d["v"].astype(np.float64)
T = d["tris"]
zmin, zmax = V[:, 2].min(), V[:, 2].max()
H = zmax - zmin
c = np.array([0.0, 0.5 * (V[:, 1].min() + V[:, 1].max()), 0.5 * (zmin + zmax)])
SCALE = 1.06 * H


def render(view):
    if view == "front":
        u = (V[:, 0] - c[0]); vv = -(V[:, 2] - c[2]); depth = -V[:, 1]
        light = np.array([0.2, -0.9, 0.3])
    elif view == "back":
        u = -(V[:, 0] - c[0]); vv = -(V[:, 2] - c[2]); depth = V[:, 1]
        light = np.array([-0.2, 0.9, 0.3])
    elif view == "left":
        u = V[:, 1] - c[1]; vv = -(V[:, 2] - c[2]); depth = V[:, 0]
        light = np.array([0.9, -0.3, 0.25])
    else:  # right
        u = -(V[:, 1] - c[1]); vv = -(V[:, 2] - c[2]); depth = -V[:, 0]
        light = np.array([-0.9, -0.3, 0.25])
    px = u / SCALE * RES + RES / 2
    py = vv / SCALE * RES + RES / 2
    tri = V[T]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    light = light / np.linalg.norm(light)
    shade = np.clip(0.32 + 0.68 * np.abs(n @ light), 0, 1)
    zc = depth[T].mean(1)
    order = np.argsort(zc)
    img = Image.new("RGB", (RES, RES), (150, 150, 150))
    dr = ImageDraw.Draw(img)
    for i in order:
        a, b, cc = T[i]
        col = int(115 + 120 * shade[i])
        dr.polygon([(px[a], py[a]), (px[b], py[b]), (px[cc], py[cc])], fill=(col, col - 5, col - 10))
    mask = np.asarray(img).astype(float)
    sil = (np.abs(mask - BG).max(2) > 8)
    return img, sil


views = {v: render(v) for v in ("front", "left", "right", "back")}
for k, (img, _) in views.items():
    img.save(f"{BASE}/whole_clay_{k}.png")
print("rendered views", list(views))

# reference panels: p041 panel1 front, panel2 left, panel3 right, panel4 back
refs = [(f"{RC}/p041_panel{i}.png", k) for i, k in zip((1, 2, 3, 4), ("front", "left", "right", "back"))]


def ref_mask(arr):
    bg = arr[0, 0].astype(float)
    m = np.abs(arr.astype(float) - bg).max(2) > 18
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    if n > 1:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
    return m


sup_tiles = []
for p, k in refs:
    r = Image.open(p).convert("RGB")
    # upscale reference to 900 tall for display
    sc = 900.0 / r.height
    r = r.resize((int(r.width * sc), 900), Image.LANCZOS)
    arr = np.asarray(r).astype(np.uint8)
    rm = ref_mask(arr)
    ys, xs = np.where(rm)
    if len(ys) == 0:
        sup_tiles.append(r); continue
    ry0, ry1, rx0, rx1 = ys.min(), ys.max(), xs.min(), xs.max()
    sil = views[k][1]
    ys2, xs2 = np.where(sil)
    sy0, sy1, sx0, sx1 = ys2.min(), ys2.max(), xs2.min(), xs2.max()
    # scale from figure height; centre x by the HEAD region (not the asymmetric sari bbox)
    f = (ry1 - ry0 + 1) / (sy1 - sy0 + 1)
    h_ref = ry0 + max(1, int(0.18 * (ry1 - ry0)))
    hx_ref = xs[(ys <= h_ref)].mean()
    h_sil = sy0 + max(1, int(0.13 * (sy1 - sy0)))
    hx_sil = xs2[(ys2 <= h_sil)].mean()
    mask_img = Image.fromarray((sil * 255).astype(np.uint8))
    nw, nh = max(1, int(mask_img.width * f)), max(1, int(mask_img.height * f))
    mask_r = np.asarray(mask_img.resize((nw, nh), Image.NEAREST)) > 128
    canvas = np.zeros((900, arr.shape[1]), bool)
    tx = int(hx_ref - hx_sil * f)
    ty = int(ry0 - sy0 * f)
    y0, x0 = max(0, ty), max(0, tx)
    y1, x1 = min(900, ty + nh), min(arr.shape[1], tx + nw)
    sy0c, sx0c = y0 - ty, x0 - tx
    canvas[y0:y1, x0:x1] = mask_r[sy0c:sy0c + (y1 - y0), sx0c:sx0c + (x1 - x0)]
    edge = canvas & ~ndimage.binary_erosion(canvas, iterations=2)
    out = arr.copy()
    out[edge] = np.array([0, 255, 255], np.uint8)
    img = Image.fromarray(out)
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, 190, 18], fill=(0, 0, 0)); dr.text((4, 3), f"SUPER {k}", fill=(255, 255, 255))
    img.save(f"{BASE}/whole_sup_{k}.png")
    sup_tiles.append(img)

W = sum(t.width for t in sup_tiles) + 6 * (len(sup_tiles) - 1)
can = Image.new("RGB", (W, 900), (30, 30, 30))
x = 0
for t in sup_tiles:
    can.paste(t, (x, 0)); x += t.width + 6
can.save(f"{BASE}/gnm_whole_superimpose.png")
print("saved gnm_whole_superimpose.png", can.size)

# clay grid 4 views
clay = [views[k][0].resize((450, 450), Image.LANCZOS) for k in ("front", "left", "right", "back")]
grid = Image.new("RGB", (450 * 4 + 18, 450), (30, 30, 30))
for i, im in enumerate(clay):
    grid.paste(im, (i * 456, 0))
grid.save(f"{BASE}/gnm_whole_clay_grid.png")
print("saved gnm_whole_clay_grid.png", grid.size)

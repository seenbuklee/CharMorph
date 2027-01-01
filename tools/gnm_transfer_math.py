"""Pure-numpy geometry maths for the GNM -> CharMorph transfer.

No bpy imports. Used by tools/gnm_gn_transfer.py inside Blender and by
tests/test_gnm_transfer_math.py outside Blender.
"""
import itertools

import numpy as np

try:
    from scipy.spatial import cKDTree as _ScipyKD
except Exception:  # Blender python has mathutils.kdtree, no scipy
    _ScipyKD = None


def build_kd(points):
    pts = np.asarray(points, dtype=np.float64)
    if _ScipyKD is not None:
        return ("scipy", _ScipyKD(pts))
    from mathutils import kdtree  # Blender only
    kd = kdtree.KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert((float(p[0]), float(p[1]), float(p[2])), i)
    kd.balance()
    return ("mathutils", kd)


def kd_query(tree, points, k=1):
    """Return (dist (N,k), idx (N,k))."""
    kind, kd = tree
    pts = np.asarray(points, dtype=np.float64)
    if kind == "mathutils":
        k = int(min(k, getattr(kd, "n", k)))
    if kind == "scipy":
        d, idx = kd.query(pts, k=k)
        if k == 1:
            d = d[:, None]; idx = idx[:, None]
        return np.asarray(d), np.asarray(idx)
    N = len(pts)
    idx = np.empty((N, k), dtype=np.int64)
    dist = np.empty((N, k), dtype=np.float64)
    for i, p in enumerate(pts):
        res = kd.find_n((float(p[0]), float(p[1]), float(p[2])), k)
        if not res:
            res = [(None, 0, 1e30)]
        for j, (_, ix, dd) in enumerate(res):
            idx[i, j] = ix; dist[i, j] = dd
    return dist, idx


def umeyama(A, B):
    """Similarity mapping A -> B: B ~ s * R @ A + t. A, B are (N, 3)."""
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    ca, cb = A.mean(0), B.mean(0)
    A0, B0 = A - ca, B - cb
    U, S, Vt = np.linalg.svd(B0.T @ A0)
    d = np.sign(np.linalg.det(U @ Vt))
    D = np.diag([1.0, 1.0, d])
    R = U @ D @ Vt
    s = float((S * np.diag(D)).sum() / (A0 ** 2).sum())
    t = cb - s * R @ ca
    return s, R, t


def _pca(P):
    c = P.mean(0)
    Pc = P - c
    w, V = np.linalg.eigh(np.cov(Pc.T))
    idx = np.argsort(w)[::-1]
    return c, V[:, idx], np.sqrt(np.maximum(w[idx], 1e-30))


def pca_init(A, B):
    """Return 4 candidate similarity maps (s, R, t) from cloud A to cloud B."""
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    ca, Va, sa = _pca(A)
    cb, Vb, sb = _pca(B)
    out = []
    for signs in itertools.product([1, -1], repeat=3):
        R = Vb @ np.diag(signs) @ Va.T
        if np.linalg.det(R) < 0:
            continue
        s = float(np.sqrt((sb ** 2).sum() / (sa ** 2).sum()))
        t = cb - s * R @ ca
        out.append((s, R, t))
    return out[:4]


def _rot_trans(A, B, s):
    """Best rotation R and translation t for B ~ s*R@A + t with fixed scale s."""
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    ca, cb = A.mean(0), B.mean(0)
    U, S, Vt = np.linalg.svd((B - cb).T @ (A - ca))
    d = np.sign(np.linalg.det(U @ Vt))
    R = U @ np.diag([1.0, 1.0, d]) @ Vt
    t = cb - s * R @ ca
    return R, t


def icp_similarity(A, B, s, R, t, iters=12):
    """Refine similarity A -> B with nearest-vertex ICP. Returns (s,R,t,mean_nn).

    Scale change per iteration is clamped to +-10 percent so a degenerate
    nearest-vertex correspondence cannot blow up the scale.
    """
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    tree = build_kd(B)
    best = None
    for _ in range(iters):
        proj = (s * (R @ A.T)).T + t
        d, idx = kd_query(tree, proj, 1)
        d = d[:, 0]; idx = idx[:, 0]
        mean_nn = float(d.mean())
        if best is not None and mean_nn > best[0] * 1.02:
            break
        if best is None or mean_nn < best[0]:
            best = (mean_nn, s, R.copy(), t.copy())
        s2, R2, t2 = umeyama(A, B[idx])
        s_new = float(np.clip(s2, s * 0.9, s * 1.1))
        R_new, t_new = _rot_trans(A, B[idx], s_new)
        s, R, t = s_new, R_new, t_new
    if best is None:
        proj = (s * (R @ A.T)).T + t
        d, _ = kd_query(tree, proj, 1)
        best = (float(d[:, 0].mean()), s, R, t)
    return best[1], best[2], best[3], best[0]


def icp_surface(A, vertsB, trisB, s, R, t, iters=10, k=16):
    """Point-to-surface similarity ICP: map A onto the triangle mesh B."""
    A = np.asarray(A, dtype=np.float64)
    vertsB = np.asarray(vertsB, dtype=np.float64)
    trisB = np.asarray(trisB, dtype=np.int64)
    best = None
    for _ in range(iters):
        proj = s * (A @ R.T) + t
        ti, bary, dist = nearest_on_tris(proj, vertsB, trisB, k=k)
        q = (bary[..., 0, None] * vertsB[trisB[ti, 0]]
             + bary[..., 1, None] * vertsB[trisB[ti, 1]]
             + bary[..., 2, None] * vertsB[trisB[ti, 2]])
        mean_d = float(dist.mean())
        if best is not None and mean_d > best[0] * 1.01:
            break
        if best is None or mean_d < best[0]:
            best = (mean_d, s, R.copy(), t.copy())
        s2, _, _ = umeyama(A, q)
        s_new = float(np.clip(s2, s * 0.9, s * 1.1))
        R_new, t_new = _rot_trans(A, q, s_new)
        s, R, t = s_new, R_new, t_new
    if best is None:
        proj = s * (A @ R.T) + t
        _, _, dist = nearest_on_tris(proj, vertsB, trisB, k=k)
        best = (float(dist.mean()), s, R, t)
    return best[1], best[2], best[3], best[0]


def anatomical_landmarks(P, up_axis, front_axis, up_sign=1.0, front_sign=1.0):
    """Five extreme points: [top, nose(front), back, left(max+x), right(min-x)]."""
    P = np.asarray(P, dtype=np.float64)
    up = up_sign * P[:, up_axis]
    fr = front_sign * P[:, front_axis]
    x = P[:, 0]
    h = up.max() - up.min()
    lo, hi = up.min() + 0.35 * h, up.min() + 0.75 * h
    mid = (up >= lo) & (up <= hi)
    near = np.abs(x) < 0.03 * (x.max() - x.min() + 1e-9) / 0.03 if False else np.ones(len(P), bool)
    # central band for nose/back: |x| within 20% of half-width
    halfw = 0.5 * (x.max() - x.min())
    cen = np.abs(x - 0.5 * (x.max() + x.min())) < 0.25 * halfw

    def pick(mask, score):
        idx = np.where(mask)[0]
        if len(idx) == 0:
            idx = np.arange(len(P))
        return P[idx[np.argmax(score[idx])]]

    return np.stack([
        pick(np.ones(len(P), bool), up),
        pick(mid & cen, fr),
        pick(mid & cen, -fr),
        pick(mid, x),
        pick(mid, -x),
    ])


def align_landmarks(A, upA, frontA, vertsB, trisB, upB, frontB,
                    pointsB=None, frontA_sign=1.0, frontB_sign=1.0, iters=12):
    """Landmark similarity init (up/front axis conventions per cloud) + surface ICP.

    pointsB: cloud used for the landmarks of B (defaults to vertsB); vertsB/trisB
    is the surface used by ICP.
    """
    LA = anatomical_landmarks(A, upA, frontA, front_sign=frontA_sign)
    LB = anatomical_landmarks(pointsB if pointsB is not None else vertsB,
                              upB, frontB, front_sign=frontB_sign)
    s, R, t = umeyama(LA, LB)
    out = icp_surface(A, vertsB, trisB, s, R, t, iters=iters)
    return out


def align_to_surface(A, vertsB, trisB, iters=10):
    """PCA sign candidates + point-to-surface ICP. Returns (s,R,t,mean_dist)."""
    best = None
    for s, R, t in pca_init(A, vertsB):
        out = icp_surface(A, vertsB, trisB, s, R, t, iters=iters)
        if best is None or out[3] < best[3]:
            best = out
    return best


def align_clouds(A, B, iters=12):
    """Best similarity A -> B from PCA signs + ICP. Returns (s,R,t,mean_nn)."""
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    best = None
    for s, R, t in pca_init(A, B):
        out = icp_similarity(A, B, s, R, t, iters=iters)
        if best is None or out[3] < best[3]:
            best = out
    return best


def nearest_on_tris(points, verts, tris, k=16):
    """Closest point on a triangle mesh for each point.

    Returns (tri_index (N,), bary (N,3), dist (N,)).
    Uses a KD-tree on triangle centroids and exact closest-point on the k
    shortlisted triangles.
    """
    points = np.asarray(points, dtype=np.float64)
    verts = np.asarray(verts, dtype=np.float64)
    tris = np.asarray(tris, dtype=np.int64)
    tas = verts[tris]  # (T,3,3)
    cent = tas.mean(1)
    tree = build_kd(cent)
    kk = min(int(k), len(tris))
    _, cand = kd_query(tree, points, kk)
    tri = tris[cand]  # (N,kk,3)
    a = verts[tri[..., 0]]
    b = verts[tri[..., 1]]
    c = verts[tri[..., 2]]
    p = points[:, None, :]
    v0 = b - a
    v1 = c - a
    v2 = p - a
    d00 = (v0 * v0).sum(-1)
    d01 = (v0 * v1).sum(-1)
    d11 = (v1 * v1).sum(-1)
    d20 = (v2 * v0).sum(-1)
    d21 = (v2 * v1).sum(-1)
    den = d00 * d11 - d01 * d01
    den = np.where(np.abs(den) < 1e-18, 1e-18, den)
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    u = 1.0 - v - w
    bar_tr = np.stack([u, v, w], axis=-1)  # (N,kk,3)
    inside = (bar_tr >= 0).all(-1)

    def edge(p, a, b):
        ab = b - a
        denom = (ab * ab).sum(-1)
        denom = np.where(denom < 1e-18, 1e-18, denom)
        t = ((p - a) * ab).sum(-1) / denom
        t = np.clip(t, 0.0, 1.0)
        q = a + t[..., None] * ab
        return q, t

    q_in = ((bar_tr[..., 0, None] * a + bar_tr[..., 1, None] * b
             + bar_tr[..., 2, None] * c))
    q_ab, t_ab = edge(p, a, b)
    q_bc, t_bc = edge(p, b, c)
    q_ca, t_ca = edge(p, c, a)
    qs = [q_in, q_ab, q_bc, q_ca]
    bcs = [bar_tr,
           np.stack([1 - t_ab, t_ab, np.zeros_like(t_ab)], -1),
           np.stack([np.zeros_like(t_bc), 1 - t_bc, t_bc], -1),
           np.stack([t_ca, np.zeros_like(t_ca), 1 - t_ca], -1)]
    dists = []
    for q in qs:
        dq = np.linalg.norm(q - p, axis=-1)
        dists.append(dq)
    dists[0] = np.where(inside, dists[0], np.inf)
    dists = np.stack(dists, axis=-1)  # (N,kk,4)
    which = np.argmin(dists, axis=-1)  # (N,kk)
    best_d = np.take_along_axis(dists, which[..., None], axis=-1)[..., 0]
    bary_all = np.stack(bcs, axis=2)  # (N,kk,4,3)
    bary = np.take_along_axis(bary_all, which[..., None, None].repeat(3, -1), axis=2)[:, :, 0, :]
    pdist = best_d
    best = np.argmin(pdist, axis=1)
    rows = np.arange(len(points))
    return (cand[rows, best], bary[rows, best], pdist[rows, best])


def transfer_surface_field(points, src_neutral, src_fitted, src_tris, k=16):
    """For each point, find closest triangle on src_neutral and interpolate
    (src_fitted - src_neutral) at the barycentric point."""
    pts = np.asarray(points, dtype=np.float64)
    tri_idx, bary, dist = nearest_on_tris(pts, src_neutral, src_tris, k=k)
    tris = np.asarray(src_tris)[tri_idx]
    d = np.asarray(src_fitted, dtype=np.float64) - np.asarray(src_neutral, dtype=np.float64)
    dtri = d[tris]  # (N,3,3)
    delta = np.einsum("nk,nkd->nd", bary, dtri)
    return delta, tri_idx, bary, dist

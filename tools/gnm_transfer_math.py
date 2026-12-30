"""Pure-numpy geometry maths for the GNM -> CharMorph transfer.

No bpy imports. Used by tools/gnm_gn_transfer.py inside Blender and by
tests/test_gnm_transfer_math.py outside Blender.
"""
import itertools

import numpy as np
from scipy.spatial import cKDTree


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
    tree = cKDTree(B)
    best = None
    for _ in range(iters):
        proj = (s * (R @ A.T)).T + t
        d, idx = tree.query(proj)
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
        best = (float(tree.query(proj)[0].mean()), s, R, t)
    return best[1], best[2], best[3], best[0]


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
    tree = cKDTree(cent)
    kk = min(int(k), len(tris))
    _, cand = tree.query(points, k=kk)
    if kk == 1:
        cand = cand[:, None]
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

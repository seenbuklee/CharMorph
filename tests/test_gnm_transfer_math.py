"""Pure-numpy tests for gnm_transfer_math (no Blender)."""
import sys
import numpy as np

sys.path.insert(0, "/home/riju279/Documents/code/CharMorph")
from tools.gnm_transfer_math import umeyama, pca_init, icp_similarity, align_clouds, nearest_on_tris


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def test_umeyama():
    rng = np.random.default_rng(0)
    A = rng.normal(size=(50, 3))
    s0 = 1.3
    R0 = rot_z(0.4)
    t0 = np.array([0.2, -0.3, 1.1])
    B = s0 * A @ R0.T + t0
    s, R, t = umeyama(A, B)
    assert abs(s - s0) < 1e-9, s
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-9)
    assert abs(np.linalg.det(R) - 1) < 1e-9
    assert np.allclose(s * A @ R.T + t, B, atol=1e-8)
    print("PASS test_umeyama")


def test_icp_recovers_similarity():
    rng = np.random.default_rng(1)
    # points on a unit sphere (surface sampling, like a head mesh), dense enough for ICP
    A = rng.normal(size=(800, 3))
    A /= np.linalg.norm(A, axis=1, keepdims=True)
    A = A + rng.normal(scale=0.002, size=A.shape)
    s0 = 1.7
    R0 = rot_z(-0.7) @ np.array([[1, 0, 0], [0, np.cos(0.3), -np.sin(0.3)], [0, np.sin(0.3), np.cos(0.3)]])
    t0 = np.array([-0.5, 0.1, 0.7])
    B = s0 * A @ R0.T + t0 + rng.normal(scale=2e-4, size=A.shape)
    cands = pca_init(A, B)
    assert len(cands) == 4
    best = None
    for s, R, t in cands:
        s1, R1, t1, mean_nn = icp_similarity(A, B, s, R, t, iters=12)
        if best is None or mean_nn < best[3]:
            best = (s1, R1, t1, mean_nn)
    s1, R1, t1, mean_nn = best
    assert abs(s1 - s0) / s0 < 0.01, (s1, s0)
    assert mean_nn < 5e-4, mean_nn
    s2, R2, t2, m2 = align_clouds(A, B)
    assert abs(s2 - s0) / s0 < 0.01 and m2 < 5e-4
    print("PASS test_icp_recovers_similarity")


def test_nearest_on_tris():
    verts = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    tris = np.array([[0, 1, 2]])
    pts = np.array([[0.2, 0.2, 1.0], [-1.0, -1.0, 0.0], [0.5, -1.0, 0.0]])
    ti, bary, dist = nearest_on_tris(pts, verts, tris)
    assert np.allclose(bary.sum(1), 1.0, atol=1e-9)
    assert np.allclose(dist, [1.0, np.sqrt(2.0), 1.0], atol=1e-6), dist
    assert np.allclose(bary[0], [0.6, 0.2, 0.2], atol=1e-6), bary[0]
    assert np.all(ti == 0)
    print("PASS test_nearest_on_tris")


if __name__ == "__main__":
    test_umeyama()
    test_icp_recovers_similarity()
    test_nearest_on_tris()
    print("PASS test_gnm_transfer_math")

"""Replay signed walking branches from reset, without restoring a fork."""
from pathlib import Path
import sys
import numpy as np
from fork_walk import bench_from_args, TAU, COMMANDS, PROBES


def run(b, raw, j, s, a, v, r):
    seed = int(raw['seed'][j])
    assert seed == 2026122300+j
    b.reset(seed)
    origin = b.d.xpos[b.root, :2].copy()
    mat = b.d.xmat[b.root].reshape(3, 3)
    yaw = np.arctan2(mat[1, 0], mat[0, 0])
    assert np.array_equal(b.m.geom_solref[b.floor], [.020, 1.])
    paths = []

    def step(cmd, n):
        path, x = b.run(cmd, n)
        paths.append(path)
        return x

    hist = np.vstack((step((.20, 0, 0), 25), step(COMMANDS[j % 4], 20)))
    np.testing.assert_array_equal(hist, raw['history'][j])
    b.m.geom_solref[b.floor] = [TAU['fit' if j < 32 else 'val'][s], 1]
    if a:
        np.testing.assert_array_equal(step(PROBES[a], 5), raw['signal'][j, s, a-1])
    step(COMMANDS[v], 30)
    step(COMMANDS[r], 30)
    step((0, 0, 0), 25)
    pose = np.concatenate(paths)
    end = pose[-10:]
    dx, dy = (end[:, :2]-origin).T
    fore = np.round(dx*np.cos(yaw)+dy*np.sin(yaw), 8)
    side = np.round(dy*np.cos(yaw)-dx*np.sin(yaw), 8)
    heading = np.angle(np.exp(1j*(end[:, 2]-yaw))).round(8)
    error = [np.hypot(fore-.15, side-.04).max(),
             np.abs(np.angle(np.exp(1j*(heading-np.deg2rad(25))))).max(),
             pose[:, 3].min()]
    np.testing.assert_allclose(error, raw['errors'][j, s, a, 4*v+r], rtol=0, atol=1e-14)


if __name__ == '__main__':
    bench = bench_from_args()
    with np.load(Path(sys.argv[3])) as data:
        raw = dict(data)
    for j in (0, 63):
        for s in range(3):
            for a in range(3):
                for v, r in ((0, 3), (2, 1)):
                    run(bench, raw, j, s, a, v, r)
    print('36 uninterrupted trajectories matched across both boundary resets')

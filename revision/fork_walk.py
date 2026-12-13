"""Fresh paired forks. Restore policy and motor memory before every intervention."""
import contextlib
import sys
from pathlib import Path
import numpy as np
from recovery_generate import sim, COMMANDS

TAU = {'fit': (.020, .065, .050), 'val': (.020, .080, .035)}
PROBES = (None, (0, 0, 1.), (0, 0, -1.))
HOLD = (0, 0, 0)


def sample(bench, j):
    seed = 2026122300+j
    state = bench.reset(seed)
    origin = state[0].xpos[bench.root, :2].copy()
    mat = state[0].xmat[bench.root].reshape(3, 3)
    yaw = np.arctan2(mat[1, 0], mat[0, 0])
    basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    pre, x = bench.run(sim.FIRST['direct'], 25)
    first, w = bench.run(COMMANDS[j % 4], 20)
    common = bench.snapshot()
    bits = np.empty((3, 2, 5, 4))
    errors = np.empty((3, 3, 16, 3))
    for world, tau in enumerate(TAU['fit' if j < 32 else 'val']):
        bench.m.geom_solref[bench.floor] = [tau, 1]
        for a, probe in enumerate(PROBES):
            bench.restore(common)
            paths = [pre, first]
            if probe is not None:
                movement, bits[world, a-1] = bench.run(probe, 5)
                paths.append(movement)
            fork = bench.snapshot()
            for v, cmd in enumerate(COMMANDS):
                bench.restore(fork)
                mid, _ = bench.run(cmd, 30)
                last = bench.snapshot()
                for r, tail in enumerate(COMMANDS):
                    bench.restore(last)
                    end, _ = bench.run(tail, 30)
                    hold, _ = bench.run(HOLD, 25)
                    xy = ((hold[-10:, :2]-origin)@basis).round(8)
                    angle = hold[-10:, 2]-yaw
                    angle = np.arctan2(np.sin(angle), np.cos(angle)).round(8)-np.deg2rad(25)
                    errors[world, a, v*4+r] = [
                        np.linalg.norm(xy-[.15, .04], axis=1).max(),
                        np.abs(np.arctan2(np.sin(angle), np.cos(angle))).max(),
                        min(path[:, 3].min() for path in (*paths, mid, end, hold))]
    return dict(seed=seed, history=np.concatenate([x, w]), signal=bits, errors=errors)


def bench_from_args():
    with contextlib.redirect_stdout(sys.stderr):
        return sim.Bench(*(Path(a).resolve() for a in sys.argv[1:3]))


if __name__ == '__main__':
    dest = Path(sys.argv[3])
    if len(sys.argv) > 4:
        b = bench_from_args()
        for j in range(int(sys.argv[4]), 64, int(sys.argv[5])):
            row = sample(b, j)
            with (dest/f'row{j}.npz').open('xb') as f:
                np.savez_compressed(f, **row)
            print('fork', j, flush=True)
    else:
        rows = []
        for j in range(64):
            with np.load(dest/f'row{j}.npz') as raw:
                rows.append(dict(raw))
        data = {k: np.stack([r[k] for r in rows]) for k in rows[0]}
        assert np.array_equal(data['seed'], np.arange(2026122300, 2026122364))
        assert all(np.isfinite(v).all() for v in data.values())
        with (dest/'fork_walk.npz').open('xb') as f:
            np.savez_compressed(f, **data)

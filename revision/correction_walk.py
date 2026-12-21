"""Generate one paired duration intervention from the amendment 16 MicroDuck bank."""

import argparse
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from calibration_walk import Bench, approach, commands, hold, probes, scaled

ROOT = Path(__file__).resolve().parent
MOVES = [None, hold, probes[1], probes[2]]
GAINS = (0.6, 1.4)
SECOND = (30, 35)
OLD = [0, 2, 3]


class LoggedBench(Bench):
    def __init__(self, rl, walk):
        super().__init__(rl, walk)
        # Observe the real commands with the effective supply voltage inside BAM.
        actuator = self.motor.model.actuator
        control, torque = actuator.compute_control, actuator.compute_torque
        assert actuator.max_current is None and self.m.nu == 15
        idx = self.motor.act_indexes
        assert np.all(self.m.actuator_forcelimited[idx])
        bounds = self.m.actuator_forcerange[idx]
        assert np.array_equal(-bounds[:, 0], bounds[:, 1])
        limit = bounds[:, 1]
        pwm = actuator.max_pwm
        self.counter = [0, 0, 0]

        def observe_control(*args):
            v = control(*args)
            self.counter[0] += 1
            self.counter[1] += np.count_nonzero(np.abs(v) >= actuator.vin * pwm)
            return v

        def observe_torque(*args):
            tq = torque(*args)
            self.counter[2] += np.count_nonzero(np.abs(tq) > limit)
            return tq

        actuator.compute_control = observe_control
        actuator.compute_torque = observe_torque

    def segment(self, cmd, n):
        start = self.d.time
        self.counter = [0, 0, 0]
        pose, obs = self.run(cmd, n)
        elapsed = self.d.time - start
        assert self.counter[0] == 4 * n and abs(elapsed - 0.020 * n) < 1e-10
        assert max(abs(cmd[0]), abs(cmd[1])) <= 0.30 and abs(cmd[2]) <= 1.50
        assert np.allclose(self.p.command[:3], cmd, atol=1e-6, rtol=0)
        assert not self.d.warning.number.any()
        return pose, obs, np.array([n, round(1000 * elapsed), *self.counter], dtype=np.int32)


def outcome(pose, origin, basis, yaw):
    last = pose[-10:]
    xy = ((last[:, :2] - origin) @ basis).round(8)
    z = last[:, 2] - yaw
    e = np.arctan2(np.sin(z), np.cos(z)).round(8) - np.deg2rad(25)
    return [
        np.linalg.norm(xy - [0.15, 0.04], axis=1).max(),
        np.abs(np.arctan2(np.sin(e), np.cos(e))).max(),
        pose[:, 3].min(),
    ]


def generate(b, j):
    origin, yaw, pre, hist = approach(b, j)
    common = b.snapshot()
    c, s = np.cos(yaw), np.sin(yaw)
    basis = np.array([[c, -s], [s, c]])
    # Store shared prefixes once, then the state and telemetry for every fork.
    shape = (2, 4, 9, 9, 2)
    errors = np.empty(shape + (3,))
    phases = np.empty(shape + (4, 5), np.int32)
    signals = np.zeros((2, 4, 5, 4))
    terminal = np.empty(shape + (10, 4))
    check = {}
    for w, g in enumerate(GAINS):
        for a, p in enumerate(MOVES):
            b.restore(common)
            first = np.empty((0, 4))
            log0 = np.zeros(5, dtype=np.int32)
            if p is not None:
                first, signals[w, a], log0 = b.segment(scaled(p, g), 5)
            fork = b.snapshot()
            for u, one in enumerate(commands):
                b.restore(fork)
                mid, _, log1 = b.segment(scaled(one, g), 30)
                last = b.snapshot()
                for v, two in enumerate(commands):
                    b.restore(last)
                    end, _, log2 = b.segment(scaled(two, g), 30)
                    endstate = b.snapshot()
                    for d, length in enumerate(SECOND):
                        if d:
                            b.restore(endstate)
                            extra, _, log3 = b.segment(scaled(two, g), length - 30)
                        else:
                            extra = np.empty((0, 4))
                            log3 = np.zeros_like(log2)
                        stop, _, log4 = b.segment(hold, 25)
                        pose = np.vstack((pre, first, mid, end, extra, stop))
                        key = (w, a, u, v, d)
                        errors[key] = outcome(pose, origin, basis, yaw)
                        phases[key] = [log0, log1, log2 + log3, log4]
                        terminal[key] = pose[-10:]
                        if j in (0, 31, 32, 63) and (u, v) in ((0, 3), (8, 4)):
                            check[key] = pose
    assert np.isfinite(errors).all() and np.isfinite(terminal).all()
    # Independent uninterrupted replay of both windows and all four movement arms.
    for (w, a, u, v, d), ref in check.items():
        _, _, pre2, h = approach(b, j)
        np.testing.assert_array_equal(hist, h)
        seq = [pre2]
        if a:
            p, obs = b.run(scaled(MOVES[a], GAINS[w]), 5)
            np.testing.assert_array_equal(obs, signals[w, a])
            seq.append(p)
        for cmd, n in [(commands[u], 30), (commands[v], SECOND[d]), (hold, 25)]:
            seq.append(b.run(scaled(cmd, GAINS[w]), n)[0])
        np.testing.assert_array_equal(ref, np.vstack(seq))
    return dict(
        seed=np.array(2026122400 + j),
        history=hist,
        signals=signals,
        errors=errors,
        telemetry=phases,
        terminal=terminal,
        replays=np.array(len(check)),
    )


def validate(row, j):
    assert row["seed"] == 2026122400 + j
    with np.load(ROOT / "calibration.npz") as z:
        np.testing.assert_array_equal(row["history"], z["history"][j])
        np.testing.assert_array_equal(row["signals"][:, 2:], z["signal"][j])
    with np.load(ROOT / f"calibration_errors{16 * (j // 16)}.npz") as raw:
        np.testing.assert_array_equal(row["errors"][..., 0, :][:, OLD], raw["errors"][j % 16])
    # Waiting at zero commanded yaw cannot itself distinguish the gain.
    np.testing.assert_array_equal(row["signals"][0, 1], row["signals"][1, 1])
    log = row["telemetry"]
    assert np.array_equal(log[..., 0] * 20, log[..., 1])
    assert np.array_equal(log[..., 0] * 4, log[..., 2])
    assert (log[..., 3:] <= log[..., 2:3] * 15).all()
    for a in range(4):
        for d, length in enumerate(SECOND):
            assert (log[:, a, :, :, d, :, 0] == [5 if a else 0, 30, length, 25]).all()


def init():
    global robot
    robot = LoggedBench(Path(os.environ["RL"]).resolve(), Path(os.environ["WALK"]).resolve())


def work(pair):
    out, j = pair
    dest = out / f"{j:02d}.npz"
    if dest.exists():
        with np.load(dest) as z:
            validate(z, j)
    else:
        row = generate(robot, j)
        tmp = dest.with_suffix(".partial.npz")
        np.savez_compressed(tmp, **row)
        try:
            validate(row, j)
        except Exception:
            import traceback

            traceback.print_exc()
            raise
        tmp.replace(dest)
    return j


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--count", type=int, default=64)
    args = p.parse_args()
    assert __debug__ and 1 <= args.count <= 64
    args.out.mkdir(exist_ok=True, parents=True)
    t = time.monotonic()
    with ProcessPoolExecutor(args.jobs, initializer=init) as pool:
        for i in pool.map(work, [(args.out, j) for j in range(args.count)]):
            print("validated", i, "seconds", round(time.monotonic() - t, 1), flush=True)

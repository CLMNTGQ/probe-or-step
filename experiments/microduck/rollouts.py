"""Branch the pinned Pollen CPU rehearsal, including actuator and policy memory."""
import argparse
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import sys

import mujoco as mj
import numpy as np
import onnxruntime as ort

WALK_SHA = "ce894d30b3343036d499bfac1102bdaa58d59a21c1b58401ecb70fb6a2f63e0a"
# (forward m/s, lateral m/s, yaw rad/s), using the upstream velocity contract.
FIRST = {"direct": (0.20, 0, 0), "probe": (0, 0, 1.0)}
FOLLOW = [(0.18, 0, 0.35), (0.23, 0, 0.65), (0.28, 0, 1.0)]
SUPPORTS = {"firm": 0.02, "soft": 0.065}


class Bench:
    def __init__(self, rl, walk):
        if hashlib.sha256(walk.read_bytes()).hexdigest() != WALK_SHA:
            raise ValueError("Unexpected walking policy checksum")
        sys.path[:0] = [str(rl / "scripts"), str(rl / "src")]
        import infer_policy as ip
        self.ip = ip
        self.m, self.d, self.motor, _ = ip.load_mujoco_with_bam(
            str(rl / ip.MICRODUCK_XML), ip.load_bam_model(200, 7.4, None),
            0.005, 0.1, 6)
        self.p = ip.PolicyInference(self.m, self.d, walking_onnx_path=str(walk),
                                    bam_ctrl=self.motor, use_projected_gravity=True,
                                    new_cmd_obs=True)
        options = ort.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        self.p.walking_session = self.p.ort_session = ort.InferenceSession(
            str(walk), options, providers=["CPUExecutionProvider"])
        self.floor = self.m.geom("floor").id
        self.m.geom_priority[self.floor] = 2
        self.root = self.m.body("trunk_base").id
        self.damping = self.m.dof_damping.copy()
        self.friction = self.m.dof_frictionloss.copy()

    def reset(self, seed):
        rng = np.random.default_rng(seed)
        self.m.geom_solref[self.floor] = [SUPPORTS["firm"], 1]
        self.m.dof_damping[:] = self.damping
        self.m.dof_frictionloss[:] = self.friction
        mj.mj_resetData(self.m, self.d)
        self.d.qpos[2] = 0.125
        self.d.qpos[self.p.joint_qpos_indices] = self.p.default_pose + rng.normal(
            0, 0.007, self.p.n_joints)
        self.p.last_action[:] = 0
        self.motor.reset(self.d.qpos)
        self.motor.last_ts = self.d.time
        self.p.bam_delay = self.ip.BamCommandDelay(3, 6, seed)
        self.p.bam_delay.reset(self.p.full_targets(self.p.default_pose))
        mj.mj_forward(self.m, self.d)
        self.run((0, 0, 0), int(rng.integers(32, 54)))
        return self.snapshot()

    def snapshot(self):
        return (copy.copy(self.d), self.m.dof_damping.copy(), self.m.dof_frictionloss.copy(),
                self.p.last_action.copy(), copy.deepcopy(self.p.bam_delay),
                self.motor.q_target.copy(), self.motor._prev_motor_torque.copy(),
                self.motor.last_ts)

    def restore(self, snap):
        data, damping, friction, last, delay, target, torque, time = snap
        self.d = self.p.data = self.motor.mujoco_data = copy.copy(data)
        self.m.dof_damping[:] = damping
        self.m.dof_frictionloss[:] = friction
        self.p.last_action = last.copy()
        self.p.bam_delay = copy.deepcopy(delay)
        self.motor.q_target = target.copy()
        self.motor._prev_motor_torque = torque.copy()
        self.motor.last_ts = time

    def run(self, cmd, ticks):
        self.p.vel_cmd[:] = cmd
        self.p._update_command()
        pose, signals = [], []
        for _ in range(ticks):
            self.p.apply_action(self.p.infer())
            for _ in range(4):
                self.p.bam_delay.apply(self.motor)
                self.motor.update()
                mj.mj_step(self.m, self.d)
            # Read MuJoCo's last evaluated kinematics (up to one 5 ms substep old).
            if getattr(self, "record_tick", None) is not None:
                self.record_tick(cmd)
            rotation = self.d.xmat[self.root].reshape(3, 3)
            pose.append([*self.d.xpos[self.root, :2], np.arctan2(rotation[1, 0], rotation[0, 0]),
                         rotation[2, 2]])
            signals.append([*self.p.get_base_ang_vel(), np.linalg.norm(self.p.get_joint_vel())])
        return np.array(pose), np.array(signals)

    def sample(self, seed):
        init = self.reset(seed)
        origin = init[0].xpos[self.root, :2].copy()
        rotation = init[0].xmat[self.root].reshape(3, 3)
        yaw = np.arctan2(rotation[1, 0], rotation[0, 0])
        basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
        for support, tau in SUPPORTS.items():
            self.m.geom_solref[self.floor] = [tau, 1]
            for branch, cmd in FIRST.items():
                self.restore(init)
                first, signals = self.run(cmd, 25)
                fork = self.snapshot()
                feature = np.sqrt(np.mean(signals ** 2, axis=0))
                for k, next_cmd in enumerate(FOLLOW):
                    self.restore(fork)
                    motion, _ = self.run(next_cmd, 80)
                    hold, _ = self.run((0, 0, 0), 25)
                    poses = np.vstack((first, motion, hold))
                    poses[:, :2] = (poses[:, :2] - origin) @ basis
                    poses[:, 2] = np.arctan2(np.sin(poses[:, 2]-yaw), np.cos(poses[:, 2]-yaw))
                    yield dict(seed=seed, support=support, branch=branch, action=k,
                               feature=feature.tolist(), fallen=bool((poses[:, 3] < 0.5).any()),
                               dwell=poses[-10:, :3].round(8).tolist())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rl", type=Path, required=True)
    cli.add_argument("--walk", type=Path, required=True)
    cli.add_argument("--start", type=int, required=True)
    cli.add_argument("--count", type=int, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    with contextlib.redirect_stdout(io.StringIO()):
        bench = Bench(args.rl.resolve(), args.walk)
    with args.output.open("w") as stream:
        for i in range(args.start, args.start + args.count):
            for row in bench.sample(i):
                stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")

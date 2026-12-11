"""Summarize paired reference poses and common clock events from a hardware checkout."""

import argparse
import numpy as np
import pandas as pd


def evaluate(poses, events):
    rows = []
    for session, block in poses.groupby("session"):
        sync = events.loc[events.session == session].sort_values("robot_s")
        if (
            len(sync) < 3
            or sync.robot_s.nunique() != len(sync)
            or not sync.camera_s.is_monotonic_increasing
        ):
            raise ValueError(
                f"{session}: need three or more distinct corresponding clock events"
            )
        x = sync.robot_s.to_numpy()
        y = sync.camera_s.to_numpy()
        if not np.isfinite(np.r_[x, y]).all() or len(np.unique(y)) != len(y):
            raise ValueError(f"{session}: invalid timestamps")
        # Use the first and last pulses for alignment, interior pulses for the residual.
        slope = (y[-1] - y[0]) / (x[-1] - x[0])
        residual = y[1:-1] - (y[0] + slope * (x[1:-1] - x[0]))
        pe = np.hypot(
            block.camera_x_m - block.reference_x_m,
            block.camera_y_m - block.reference_y_m,
        )
        he = np.abs((block.camera_yaw_deg - block.reference_yaw_deg + 180) % 360 - 180)
        if not np.isfinite(np.r_[pe, he]).all():
            raise ValueError(f"{session}: invalid pose")
        rows.append(
            dict(
                session=session,
                pose_pairs=len(pe),
                clock_pairs=len(x),
                xy_p95_cm=100 * np.quantile(pe, 0.95),
                yaw_p95_deg=np.quantile(he, 0.95),
                clock_drift_ppm=(slope - 1) * 1e6,
                max_clock_residual_ms=1000 * np.max(np.abs(residual)),
            )
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("poses")
    cli.add_argument("events")
    cli.add_argument("output")
    a = cli.parse_args()
    evaluate(pd.read_csv(a.poses), pd.read_csv(a.events)).to_csv(a.output, index=False)

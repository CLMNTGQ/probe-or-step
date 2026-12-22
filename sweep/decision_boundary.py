"""Public inputs and separate offline scoring for Démiurge's proposed 50 + 70 trial.

The caller supplies fitted, fixed policies. No training or simulator access here.
The historical 60 + 20 sweep has its own evaluator in decision.py.
"""

from dataclasses import dataclass

import numpy as np

DIRECT = 6                   # Constant prefixes 0..7 already include D.
WAIT, PROBE = 8, 9           # W and P are the two additional prefixes.
HOLD = -1                   # Zero twist, never use as a command array index.
CUTOFF, END = 50, 120


def _copy(x):
    """Plain numeric data with no view back into a larger input archive."""
    a = np.array(x, dtype=np.float64, order="C", copy=True, subok=False)
    if not np.isfinite(a).all():
        raise ValueError("Non-finite public input")
    a.flags.writeable = False
    return a


@dataclass(frozen=True, slots=True)
class Public:
    """Candidate source walks in canonical order, independent of installed world."""

    libraries: np.ndarray  # [2 candidates, 18 source walks, samples, 20 channels]
    goal_mm: tuple[float, float]
    radius_mm: float
    fee: float

    @property
    def prior(self):
        return (0.5, 0.5)

    def __post_init__(self):
        x = _copy(self.libraries)
        if x.ndim != 4 or x.shape[:2] != (2, 18) or x.shape[2] == 0 or x.shape[3] != 20:
            raise ValueError("Expect two candidate libraries with 18 walks of 20 channels")
        goal = _copy(self.goal_mm)
        radius, fee = float(self.radius_mm), float(self.fee)
        if goal.shape != (2,) or not np.isfinite(radius) or radius <= 0 or not 0 <= fee <= 1:
            raise ValueError("Invalid public goal, radius or price")
        object.__setattr__(self, "libraries", x)
        object.__setattr__(self, "goal_mm", tuple(map(float, goal)))
        object.__setattr__(self, "radius_mm", radius)
        object.__setattr__(self, "fee", fee)


def schedule(prefix):
    if type(prefix) is not int or not 0 <= prefix <= PROBE:
        raise ValueError("Unknown prefix")
    if prefix < WAIT:
        return (prefix,) * CUTOFF
    return (DIRECT,) * 30 + ((5 if prefix == PROBE else HOLD),) * 20


def _scores(x, n):
    s = _copy(x)
    if s.shape != (n,) or (s < 0).any() or (s > 1).any():
        raise ValueError(f"Expect {n} success probabilities")
    return s


def choose_prefix(public, predict):
    """Predict gross success before moving. Return (selected prefix, best free B)."""
    if type(public) is not Public:
        raise ValueError("Build a public context first")
    scores = _scores(predict(public), 10)
    best = int(scores[:PROBE].argmax())
    pick = PROBE if scores[PROBE] > scores[best] + public.fee else best
    return pick, best


def choose_suffix(public, prefix, ticks, sensors, predict, *, masked):
    """Read only synchronized post-tick samples 1..50. Never mask the gait loop."""
    if type(public) is not Public:
        raise ValueError("Build a public context first")
    commands = schedule(prefix)
    if type(masked) is not bool:
        raise ValueError("Packet permission must be explicit")
    packet = None
    if not masked:
        if not isinstance(ticks, np.ndarray) or not isinstance(sensors, np.ndarray):
            raise ValueError("Supply indexed sensor arrays")
        if ticks.shape not in ((CUTOFF,), (END,)) or sensors.shape != (len(ticks), 20):
            raise ValueError("Expect 50 or 120 indexed samples of 20 channels")
        if not np.array_equal(ticks[:CUTOFF], np.arange(1, CUTOFF + 1)):
            raise ValueError("Missing or shifted sample before the decision")
        packet = _copy(sensors[:CUTOFF])
    return int(_scores(predict(public, commands, packet), 8).argmax())


def score_pair(active, masked, best_free, fee):
    """Offline only. Compare a fixed free choice with P under both packet permissions.

    Inputs are gross success by prefix in the same context. Never derive B
    from the evaluation outcomes. Inputs include the constant starts and W.
    """
    if type(best_free) is not int or not 0 <= best_free < PROBE or not 0 <= fee <= 1:
        raise ValueError("Invalid free choice or fee")
    a, m = _scores(active, 10), _scores(masked, 10)
    b = best_free
    ip, ib = a[PROBE] - m[PROBE], a[b] - m[b]
    return dict(
        probe_packet=ip, free_packet=ib, excess=ip - ib,
        masked_motion=m[PROBE] - m[b],
        masked_net=m[PROBE] - m[b] - fee, net=a[PROBE] - a[b] - fee,
        vs_direct=a[PROBE] - a[DIRECT] - fee, vs_wait=a[PROBE] - a[WAIT] - fee,
    )

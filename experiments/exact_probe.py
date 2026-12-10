"""Enumerate the two-stage probe-or-step problem and reproduce Figure 1."""
from itertools import product
from math import isclose
from pathlib import Path


def branch_value(reliability, deadline_survival, tolerance, prior=0.5):
    """Maximize conditional success after each signal, marginalizing the hidden regime."""
    for probability in (reliability, deadline_survival, tolerance, prior):
        if not 0 <= probability <= 1:
            raise ValueError("All inputs must be probabilities in [0, 1].")
    value = 0.0
    for signal in (0, 1):
        choices = []
        for action in (0, 1):
            joint_success = 0.0
            for regime, mass in enumerate((1 - prior, prior)):
                likelihood = reliability if signal == regime else 1 - reliability
                success = 1.0 if action == regime else tolerance
                joint_success += mass * likelihood * success
            choices.append(joint_success)
        value += max(choices)
    return deadline_survival * value


def verify():
    cases = 0
    for q, s, t in product((0.5, 0.55, 0.65, 0.75, 0.85, 1.0),
                           (0.0, 0.75, 0.85, 1.0), (0.0, 0.2, 0.5, 1.0)):
        assert isclose(branch_value(q, s, t), s * (t + (1 - t) * q))
        cases += 1
    assert isclose(branch_value(0.8, 0.75, 0), 0.6)
    assert isclose(branch_value(0.5, 1, 0, prior=0.9), 0.9)
    assert isclose(branch_value(0.8, 1, 0, prior=0.9), 0.9)
    assert isclose(branch_value(0.8, 1, 0, prior=0), 1.0)
    print(f"Verified {cases} grid cases, the roadmap example and three asymmetric priors.")


def figure():
    import matplotlib as mpl
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    mpl.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "probe-or-step-v1",
                         "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    tolerances = [i / 100 for i in range(101)]
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    ax.axhline(0, color="#424950", linewidth=1)
    for direct_q, color, style in [(0.55, "#1a6977", "-"), (0.65, "#b45309", "--"),
                                    (0.75, "#53528d", "-.")]:
        gains = [100 * (branch_value(0.85, 0.85, t) - branch_value(direct_q, 1, t))
                 for t in tolerances]
        ax.plot(tolerances, gains, style, color=color, linewidth=2.5,
                label=f"Direct signal accuracy {direct_q:.0%}")
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set(xlim=(0, 1), ylim=(-18, 21), xlabel="Success of a mismatched command under the goal",
           ylabel="Probe minus direct success (percentage points)",
           title="When does probing improve the decision?")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.grid(axis="y", alpha=0.15)
    target = Path(__file__).resolve().parents[1] / "research/figures/exact-probe.svg"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    verify()
    figure()

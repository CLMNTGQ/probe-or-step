"""Cross reader fitting domain and planning stage with the same episode labels."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from latent_prediction import Predictor, load_windows, traces, score, write


def run(args):
    torch.set_num_threads(1)
    args.output.mkdir(exist_ok=True, parents=True)
    train = load_windows(args.data, range(2024, 2032))
    test = load_windows(args.test, range(7000, 7032))
    k, _, _, y = test
    rows = []
    for encoder in ("latent", "observation"):
        saved = torch.load(args.weights / f"{encoder}.pt", weights_only=True)
        net = Predictor().eval()
        net.load_state_dict(saved["net"])
        model = (net, saved["mean"], saved["std"])
        tr = traces(model, train)
        te = traces(model, test)
        scores = {}
        for fit_domain in ("observed", "predicted"):
            for stage in ("pre", "post"):
                x = tr["actual" if fit_domain == "observed" else stage]
                reader = make_pipeline(StandardScaler(), LogisticRegression(C=1)).fit(
                    x, train[-1]
                )
                scores[fit_domain, stage] = score(reader, te[stage])
        for seed, s, n in np.unique(k[:, [0, 1, 4]], axis=0):
            ids = np.flatnonzero((k[:, [0, 1, 4]] == [seed, s, n]).all(1))
            ids = ids[np.lexsort((k[ids, 3], k[ids, 2]))].reshape(2, 5)
            for pre in ("observed", "predicted"):
                for post in ("observed", "predicted"):
                    forecasts = scores[pre, "pre"][ids].max(1)
                    b = int(forecasts.argmax())
                    a = scores[post, "post"][ids].argmax(1)
                    outcomes = y[ids[np.arange(2), a]]
                    rows.append(
                        dict(
                            seed=seed,
                            support=s,
                            ticks=n,
                            encoder=encoder,
                            fit_pre=pre,
                            fit_post=post,
                            first=b,
                            action=int(a[b]),
                            direct_action=a[0],
                            probe_action=a[1],
                            direct=outcomes[0],
                            probe=outcomes[1],
                            success=outcomes[b],
                            forecast_direct=forecasts[0],
                            forecast_probe=forecasts[1],
                        )
                    )
    write(args.output / "decisions.csv", rows)
    df = pd.DataFrame(rows)
    df["group"] = np.where(df.support == 40, "intermediate", "familiar")
    summary = (
        df.groupby(["encoder", "group", "ticks", "fit_pre", "fit_post"])
        .agg(
            successes=("success", "sum"),
            episodes=("success", "size"),
            probe_choices=("first", "sum"),
        )
        .reset_index()
    )
    summary.to_csv(args.output / "summary.csv", index=False)
    paired = []
    for (enc, g, n), part in df.groupby(["encoder", "group", "ticks"]):

        def per_seed(domain):
            return (
                part[(part.fit_pre == domain) & (part.fit_post == domain)]
                .groupby("seed")
                .success.mean()
            )

        diff = (per_seed("predicted") - per_seed("observed")).to_numpy()
        lo, hi = np.quantile(
            np.random.default_rng(42).choice(diff, (5000, len(diff))).mean(1),
            [0.025, 0.975],
        )
        paired.append(
            dict(encoder=enc, group=g, ticks=n, gain=diff.mean(), ci_low=lo, ci_high=hi)
        )
    write(args.output / "paired.csv", paired)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("data", "test", "weights", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    run(p.parse_args())

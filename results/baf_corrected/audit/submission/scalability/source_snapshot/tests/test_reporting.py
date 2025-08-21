import numpy as np
import pandas as pd

from fairdefer.reporting import pareto_efficient, paired_winrates, aggregate_trials


def test_pareto_dominance():
    assert pareto_efficient([0,1,1,2], [0,1,0.5,0.9]).tolist() == [True,True,False,False]


def test_paired_winrate_and_incomplete_trials():
    rows = []
    for trial, (a,b) in enumerate([(1,2),(2,1),(1,1)]):
        for method, cost in [("OvA",a),("FairDefer-0.05",b)]:
            rows.append(dict(experiment="main", alert_rate=0.05, **{"lambda":0.057},
                             grouping="age", capacity_regime="balanced", batch_size=50,
                             experts=3, method=method, trial=trial, cost_per100=cost, complete=True))
    frame = pd.DataFrame(rows)
    rate = paired_winrates(frame).iloc[0]
    assert rate.win_rate == 1/3 and rate.ties == 1
    summary = aggregate_trials(frame, 25)
    assert not summary.publication_complete.any()
    assert (summary.cost_per100_n == 3).all()

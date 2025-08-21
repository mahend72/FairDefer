"""Synthetic software fixtures only: these are not BAF experimental evidence."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest
from scipy import stats
import yaml
import joblib
from types import SimpleNamespace

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "scripts"))
from baf_verification import (check_pair_signatures, check_saved_assignment, compare_metrics,
                              expected_paths, fingerprint, publication_issues, verified_comparisons)
from baf_verification import verify_inputs, write_verification_report
from fairdefer.reporting import report
from fairdefer.experiments import run_trial, methods_for, scenario_key
from fairdefer.metrics import confidence_interval
from fairdefer.metrics import calibration
from fairdefer.groups import protected_groups
from fairdefer.models import alert_threshold
from fairdefer.utils import digest, json_write, seed_for


class FixtureRisk:
    """Label-free fake scores solely for verifier integration tests."""
    def __init__(self, ids):
        self.encoder = SimpleNamespace(fit_ids=np.asarray(ids))

    def predict(self, X):
        return X.fixture_score.to_numpy()


def test_exact_preregistered_trial_identities():
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    paths = expected_paths(cfg)
    assert len(paths) == 13400
    counts = {phase: sum(p.startswith("raw/"+phase+"/") for p in paths)
              for phase in ("main","ablation","groups","capacities","pareto","scalability")}
    assert counts == dict(main=1200, ablation=750, groups=600, capacities=600, pareto=9750, scalability=500)
    assert any("t24_" in p for p in paths)
    assert not any("t25_" in p for p in paths)


@pytest.mark.parametrize("changed",["seed","ids","groups","capacities","observations","bundle_sha256"])
def test_pairing_rejects_any_changed_common_input(changed):
    common = dict(seed=1, ids=[1,2], groups=[0,1], capacities=[[1,0]], observations="sha", bundle_sha256="sha2")
    altered = {**common, changed:"different"}
    with pytest.raises(ValueError,match="different inputs"):
        check_pair_signatures([fingerprint(common),fingerprint(altered)])
    check_pair_signatures([fingerprint(common),fingerprint(common)])


def fixture_assignment():
    bundle = dict(ids=np.array([10,11]), p=np.array([.9,.2]),
        fn=np.array([[1,.1],[0,.3]]), fp=np.array([[0,.2],[1,.4]]),
        y_eval=np.array([1,0]), decisions_eval=np.array([[0,1],[1,0]]))
    frame = pd.DataFrame(dict(case_id=[10,11],group=[0,1],label_eval=[1,0],p_hat=[.9,.2],
        worker=[1,1],decision=[1,0],estimated_fn=[.1,.3],estimated_fp=[.2,.4],
        expected_cost=[.9*.1+.1*.057*.2,.2*.3+.8*.057*.4]))
    return frame,bundle,pd.Series({"method":"FairDefer-0.05","lambda":.057})


def test_actual_cost_is_not_expected_cost():
    frame,bundle,row = fixture_assignment()
    _,_,_,expected = check_saved_assignment(frame,bundle,np.arange(2),np.array([0,1]),row)
    assert expected.sum()>0
    assert not ((frame.label_eval!=frame.decision).any())
    with pytest.raises(AssertionError,match="replay mismatch"):
        compare_metrics({"cost_per100": 100*expected.mean()}, {"cost_per100":0})


@pytest.mark.parametrize("column",["case_id","group","label_eval","p_hat","decision","estimated_fn","estimated_fp","expected_cost"])
def test_saved_assignment_tampering_is_detected(column):
    frame,bundle,row = fixture_assignment()
    frame.loc[0,column] += 1
    with pytest.raises((AssertionError,ValueError)):
        check_saved_assignment(frame,bundle,np.arange(2),np.array([0,1]),row)


def test_win_rate_is_blocked_without_input_verification():
    with pytest.raises(ValueError,match="verified common inputs"):
        verified_comparisons(pd.DataFrame(),{"inputs_verified":False})


def test_paired_actual_cost_comparison_and_ci():
    records=[]
    for trial in range(25):
        for method in ("OvA","DeCCaF","FairDefer-0.05"):
            records.append(dict(experiment="main",trial=trial,method=method,complete=True,
                alert_rate=.05, **{"lambda":.057},grouping="age",capacity_regime="balanced",
                experts=25,batch_size=1000,cost_per100=(trial if method=="FairDefer-0.05" else 12)))
    result = verified_comparisons(pd.DataFrame(records),{"inputs_verified":True})
    assert set(result.baseline)=={"OvA","DeCCaF"}
    assert (result.paired_trials==25).all()
    assert (result.win_rate==12/25).all()
    assert (result.ties==1).all()
    assert json.loads(result.iloc[0].trial_ids)==list(range(25))
    expected = stats.t.ppf(.975,24)*np.std(np.arange(25)-12,ddof=1)/5
    np.testing.assert_allclose(result.cost_difference_ci95_half,expected)
    np.testing.assert_allclose(confidence_interval(np.arange(25))["ci95_half"],expected)


def test_frozen_alert_threshold_is_not_a_test_quota():
    selection_scores=np.array([.1,.2,.3,.4,.9])
    threshold=alert_threshold(selection_scores,.15)
    assert threshold==np.quantile(selection_scores,.85,method="higher")
    test_scores=np.array([.1,.9,.9,.95])
    # Ties included; attained test rate can be very different. No labels passed.
    assert np.mean(test_scores>=threshold)==.75


def test_publication_requires_verification_report(tmp_path):
    assert "Missing BAF verification" in publication_issues(tmp_path)[0]


def test_verifier_replays_shared_scenarios_and_rejects_corruption(tmp_path):
    # NOT real BAF: a small schema-compatible fixture inside pytest's temp dir.
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    cfg.update(trials=1,alert_rates=[.15],lambdas=[.057],experts=2,batch_size=2,
               output=str(tmp_path),data=str(tmp_path/"fixture.csv"))
    cfg["scalability"]={"batch_sizes":[2],"experts":[2]}
    cfg["solver"]["time_limit"]=2
    df=pd.DataFrame(dict(month=np.repeat(np.arange(8),20),
        customer_age=np.tile([20,60],80),income=.5,
        fixture_score=np.tile(np.linspace(.1,.9,20),8),fraud_bool=np.tile([0,1],80)))
    df.to_csv(cfg["data"],index=False)
    df=pd.read_csv(cfg["data"])
    manifest={"config":cfg,"data_sha256":digest(cfg["data"]),"source_sha256":{}}
    json_write(tmp_path/"manifest.json",manifest)
    seed=seed_for(cfg["seed"],"trial",0)
    key=scenario_key(0,.15,.057,2)
    folder=tmp_path/"models"/key
    folder.mkdir(parents=True)
    validation=df[df.month==6]
    selection=np.random.default_rng(seed_for(seed,"validation")).permutation(len(validation))[:10]
    threshold=alert_threshold(validation.fixture_score.iloc[selection].to_numpy(),.15)
    downstream=df[df.month.isin([4,5]) & (df.fixture_score>=threshold)]
    fitted={"alert":FixtureRisk(df[df.month.isin([0,1,2,3])].index),
            "automated":FixtureRisk(df[df.month.isin([4,5])].index),
            "hem":SimpleNamespace(encoder=SimpleNamespace(fit_ids=downstream.index.to_numpy()))}
    joblib.dump(fitted,folder/"fitted.joblib")
    json_write(folder/"parameters.json",dict(seed=seed,threshold=threshold,fit_provenance={
        "upstream":[0,1,2,3],"downstream":[4,5],"selection":[6],"calibration":[6]}))
    for role, frame in (("downstream",downstream),("selection",validation.iloc[selection]),
                         ("calibration",validation.drop(validation.index[selection]))):
        pd.DataFrame(dict(case_id=frame.index,month=frame.month,observed_worker=1,
                          decision=frame.fraud_bool,label=frame.fraud_bool)).to_parquet(folder/f"observations_{role}.parquet",index=False)
    json_write(folder/"training_complete.json",dict(test_accessed=False,
        fitted_sha256=digest(folder/"fitted.joblib"),parameters_sha256=digest(folder/"parameters.json")))
    json_write(tmp_path/"frozen.json",dict(manifest_sha256=digest(tmp_path/"manifest.json"),
        validation_months=[6],test_months=[7],test_labels_accessed=False,
        files={str((folder/n).relative_to(tmp_path)):digest(folder/n) for n in ("fitted.joblib","parameters.json")}))
    test=df[(df.month==7)&(df.fixture_score>=threshold)]
    n=len(test)
    fn=np.tile([1,.2,.3],(n,1))
    fp=np.tile([0,.1,.2],(n,1))
    bundle=dict(seed=seed,key=key,ids=test.index.to_numpy(),X=test.drop(columns=["month","fraud_bool"]),
        p=test.fixture_score.to_numpy(),fn=fn,fp=fp,rates_fn=fn,rates_fp=fp,
        y_eval=test.fraud_bool.to_numpy(),decisions_eval=np.column_stack([np.zeros(n),test.fraud_bool,test.fraud_bool]),
        threshold=threshold,total_test_n=20,achieved_alert_rate=n/20,unalerted_fn_eval=0)
    cal_rows=[]
    for grouping in cfg["groupings"]:
        for scope,frame in (("alerts",test),("all_test",df[df.month==7])):
            g=protected_groups(frame.drop(columns=["month","fraud_bool"]),grouping,50,seed_for(seed,"groups"))
            for group in (0,1):
                selected=frame[g==group]
                cal_rows.append(dict(seed=seed,trial=0,alert_rate=.15,**{"lambda":.057},experts=2,
                    grouping=grouping,scope=scope,group=group,**calibration(selected.fraud_bool.to_numpy(),selected.fixture_score.to_numpy())))
    pd.DataFrame(cal_rows).to_csv(folder/"calibration.csv",index=False)
    joblib.dump(bundle,folder/"test_inputs.joblib")
    json_write(folder/"evaluation_receipt.json",dict(frozen_sha256=digest(tmp_path/"frozen.json"),
        bundle_sha256=digest(folder/"test_inputs.joblib"),test_months=[7]))
    for method,fair in methods_for(cfg,"main"):
        run_trial(cfg,bundle,tmp_path,"main",0,.15,.057,"age","balanced",2,method,fair)
    result=verify_inputs(tmp_path)
    assert not result["errors"],result["errors"]
    assert result["inputs_verified"] and result["complete_scenarios"]==8
    assert not result["study_complete"]  # Other experimental stages are missing.
    alerts=pd.read_csv(tmp_path/"audit/test_alerts.csv")
    assert alerts.validation_threshold_replayed.all()
    assert alerts.iloc[0].alerted_test_n==n
    snapshot=tmp_path/"audit/manuscript_before_results.tex"
    snapshot.write_text(Path("Fairdefer-manuscript.tex").read_text())
    report(tmp_path,snapshot,figures=False)
    write_verification_report(tmp_path,result)
    assert (tmp_path/"audit/manuscript_comparison.md").exists()
    comparisons=pd.read_csv(tmp_path/"audit/paired_comparisons.csv")
    assert len(comparisons)==12
    assert (comparisons.paired_trials==1).all()
    quantities=pd.read_csv(tmp_path/"audit/expected_and_realised_trials.csv")
    assert {"expected_cost_per100","cost_per100","expected_eo","realised_eo"} <= set(quantities)
    assert any("incomplete" in issue for issue in publication_issues(tmp_path))
    # A main-only audit must not read files being written by later phases.
    unfinished=tmp_path/"raw/ablation/unfinished/trial.csv"
    unfinished.parent.mkdir(parents=True)
    unfinished.write_text("not a finished CSV")
    scoped=verify_inputs(tmp_path,phase="main",audit_dir=tmp_path/"audit/main_stage/audit")
    assert scoped["study_complete"] and scoped["audit_scope"]=="main"
    assert scoped["expected_scenarios"]==8 and not scoped["errors"]
    # Alter one method's saved capacity; pairing verification must fail closed.
    logpath=next(tmp_path.glob("raw/main/*_OvA/solver.json"))
    logs=json.loads(logpath.read_text())
    logs[0]["capacities"][0]+=1
    json_write(logpath,logs)
    result=verify_inputs(tmp_path)
    assert not result["inputs_verified"] and result["errors"]

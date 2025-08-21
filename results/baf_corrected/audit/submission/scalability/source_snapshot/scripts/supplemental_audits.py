"""Read-only scientific audits of the frozen study; no fitting or routing solves."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from fairdefer.experiments import planned_training, scenario_key
from fairdefer.metrics import confidence_interval
from fairdefer.reporting import KEYS
from fairdefer.utils import digest, json_write, seed_for


def json_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v)).encode()).hexdigest()


def training_audit(out, audit_dir=None):
    out=Path(out)
    audit = Path(audit_dir) if audit_dir is not None else out/"audit"
    audit.mkdir(parents=True, exist_ok=True)
    manifest=json.loads((out/"manifest.json").read_text())
    cfg=manifest["config"]
    frozen=json.loads((out/"frozen.json").read_text())
    months=pd.read_csv(cfg["data"],usecols=["month"]).month
    rows=[]
    for plan in planned_training(cfg):
        key=scenario_key(*plan)
        folder=out/"models"/key
        row={"scenario_id":key,"seed":seed_for(cfg["seed"],"trial",plan[0]),
             "trial":plan[0],"alert_rate":plan[1],"lambda":plan[2],"experts":plan[3],
             "configuration_sha256":json_hash(cfg),"source_data_split":json.dumps(cfg["splits"],sort_keys=True),
             "training_status":"unaccounted","runtime_seconds":None,
             "runtime_missing_reason":"Per-model training duration was not recorded; file modification times are not substituted",
             "warnings":"Not separately recorded per model; consult preserved global log (some library verbosity suppressed)",
             "log_artifact":str(out/"logs/main.log"),"failure_information":""}
        try:
            receipt=json.loads((folder/"training_complete.json").read_text())
            fitted_sha=digest(folder/"fitted.joblib")
            params_sha=digest(folder/"parameters.json")
            assert receipt==dict(fitted_sha256=fitted_sha,parameters_sha256=params_sha,test_accessed=False)
            assert frozen["files"][str((folder/"fitted.joblib").relative_to(out))]==fitted_sha
            assert frozen["files"][str((folder/"parameters.json").relative_to(out))]==params_sha
            params=json.loads((folder/"parameters.json").read_text())
            fitted=joblib.load(folder/"fitted.joblib")
            encoders={}
            for name,allowed in (("alert",[0,1,2,3]),("automated",[4,5]),("hem",[4,5])):
                encoder=fitted[name].encoder
                ids=np.asarray(encoder.fit_ids,dtype=np.int64)
                assert months.loc[ids].isin(allowed).all()
                assert "fraud_bool" not in encoder.columns and "month" not in encoder.columns
                encoders[name]={"columns":encoder.columns,"categories":encoder.categories,"medians":encoder.medians,
                    "fit_ids_sha256":hashlib.sha256(ids.tobytes()).hexdigest(),"fit_n":len(ids)}
            for role,allowed in (("downstream",[4,5]),("selection",[6]),("calibration",[6])):
                obs=pd.read_parquet(folder/f"observations_{role}.parquet",columns=["case_id","month"])
                assert obs.month.isin(allowed).all()
                np.testing.assert_array_equal(months.loc[obs.case_id],obs.month)
            assert params["seed"]==row["seed"]
            row.update(training_status="successfully_completed",feature_preprocessing_sha256=json_hash(encoders),
                model_configuration_sha256=params_sha,trained_artifact_sha256=fitted_sha,
                training_receipt_sha256=digest(folder/"training_complete.json"),
                feature_definitions=json.dumps({k:v["columns"] for k,v in encoders.items()},sort_keys=True))
        except Exception as error:
            row.update(training_status="audit_failed_unclassified",failure_information=f"{type(error).__name__}: {error}")
        rows.append(row)
    frame=pd.DataFrame(rows)
    frame.to_csv(audit/"model_scenario_inventory.csv",index=False)
    checked=bool(len(frame)==len(planned_training(cfg)) and frame.training_status.eq("successfully_completed").all())
    source_ok=all(digest(p)==sha for p,sha in manifest["source_sha256"].items())
    checks={"training_encoder_ids_exclude_test":checked,"observations_use_only_downstream_or_validation":checked,
        "training_receipts_match_frozen_artifacts":checked,"source_matches_manifest":source_ok,
        "freeze_matches_manifest":frozen["manifest_sha256"]==digest(out/"manifest.json"),
        "freeze_records_no_test_labels_accessed":frozen.get("test_labels_accessed") is False,
        "fairness_grid_predeclared":frozen.get("fairness_selection")=="fixed a priori; all grid points predeclared; no test selection"}
    record={"audit_created_utc":datetime.now(timezone.utc).isoformat(),
        "audit_timing":"RETROSPECTIVE: generated after the existing gate opened; this is not a new pre-unlock audit",
        "planned_model_scenarios":len(planned_training(cfg)),"statuses":dict(Counter(frame.training_status)),
        "artifact_checks_passed":all(checks.values()),"checks":checks,
        "splits":cfg["splits"],"manifest_sha256":digest(out/"manifest.json"),"frozen_sha256":digest(out/"frozen.json"),
        "model_inventory_sha256":digest(audit/"model_scenario_inventory.csv"),
        "leakage_control_limitations":[
            "The access lock is cooperative Python role checking, not an OS-level barrier. Raw CSV labels, including month 7, are parsed and checked for binary validity during loading; no training fit or performance-based selection uses them in the inspected path.",
            "The original gate waited for all predefined training calls, stored model/config hashes and then unlocked test labels. A separately saved comprehensive pre-unlock leakage audit was not produced.",
            "Feature and expert fits use training roles; model/HEM tuning and calibration use month 6. Capacity/group rules and fairness grid are label-free and fixed. Assertions and frozen-source inspection are evidence of this path, not proof against every possible external data access.",
            "Per-model wall times, warning streams and formal retry-attempt records were not recorded by the frozen training runner. Do not infer zero warnings or fabricate runtimes."],
        "training_log":str(out/"logs/main.log")}
    json_write(audit/"leakage_audit.json",record)
    if not record["artifact_checks_passed"]:
        raise ValueError("Retrospective model/provenance checks failed; see leakage_audit.json")
    return record


def dataset_description(out):
    out=Path(out)
    if not (out/"frozen.json").exists():
        raise ValueError("Test descriptions require the existing final-evaluation gate")
    cfg=json.loads((out/"manifest.json").read_text())["config"]
    df=pd.read_csv(cfg["data"],usecols=["month","customer_age","fraud_bool"])
    df["age_group"]=(df.customer_age>=cfg["age_cutoff"]).astype(int)
    summary=df.groupby(["month","age_group"]).agg(n=("fraud_bool","size"),fraud_n=("fraud_bool","sum"),fraud_prevalence=("fraud_bool","mean")).reset_index()
    summary["group_fraction_within_month"]=summary.n/summary.groupby("month").n.transform("sum")
    from lock_evaluation_results import write_once
    write_once(out/"audit/month_age_distributions.csv", summary.to_csv(index=False).encode())
    return summary


def slack_summary(inventory):
    """All feasible constrained batches contribute, including zero slack."""
    rows=[]
    for (experiment,scenario),frame in inventory.groupby(["experiment","scenario"]):
        feasible=frame[frame.feasible]
        maps=[json.loads(s) for s in feasible.slack_values]
        names=sorted({key for mapping in maps for key in mapping})
        for name in names:
            values=np.array([mapping.get(name,0.) for mapping in maps])
            rows.append({"experiment":experiment,"scenario":scenario,"constraint":name,
                "slack_type":name.split(":")[0],"all_batches":len(frame),"feasible_batches":len(feasible),
                "failed_batches":int((~frame.feasible).sum()),"fraction_of_feasible_batches_using_slack":float((values>0).mean()),
                "applicable_batches":sum(name in mapping for mapping in maps),
                "slack_mean":float(values.mean()),"slack_median":float(np.median(values)),"slack_max":float(values.max())})
    return pd.DataFrame(rows)


def paired_tradeoffs(trials,verified,required=25):
    if not verified:
        raise ValueError("Paired trade-offs require verified common inputs")
    main=trials[trials.experiment=="main"]
    keys=[k for k in KEYS if k not in ("method","experiment")]+["trial"]
    metrics=["cost_per100","delta_eo","delta_def","delta_cost","delta_conc"]
    records=[]
    for method in ("FairDefer-0.02","FairDefer-0.05"):
        left=main[main.method==method][keys+["complete"]+metrics]
        for baseline in ("OvA","DeCCaF"):
            right=main[main.method==baseline][keys+["complete"]+metrics]
            joined=left.merge(right,on=keys,how="outer",suffixes=("_fairdefer","_baseline"),validate="one_to_one")
            joined["method"],joined["baseline"]=method,baseline
            joined["pair_complete"]=joined.complete_fairdefer.eq(True)&joined.complete_baseline.eq(True)
            for metric in metrics:
                joined[metric+"_difference"]=(joined[metric+"_fairdefer"]-joined[metric+"_baseline"]).where(joined.pair_complete)
            joined["relative_cost_difference"]=joined.cost_per100_difference/joined.cost_per100_baseline.replace(0,np.nan)
            records.append(joined)
    contrasts=pd.concat(records,ignore_index=True) if records else pd.DataFrame()
    summaries=[]
    if not contrasts.empty:
        for key,group in contrasts.groupby(keys[:-1]+["method","baseline"],dropna=False):
            row=dict(zip(keys[:-1]+["method","baseline"],key))
            valid=bool(len(group)==required and group.pair_complete.all())
            row.update(planned_trials=required,observed_pairs=len(group),complete_pairs=int(group.pair_complete.sum()),
                       comparison_valid=valid,status="COMPLETE" if valid else "INSUFFICIENT EVIDENCE: missing/failed paired trials")
            for metric in [m+"_difference" for m in metrics]+["relative_cost_difference"]:
                stats=confidence_interval(group[metric])
                # No silently selected complete-case confirmatory estimate.
                if not valid:
                    stats["mean"]=stats["ci95_half"]=np.nan
                row.update({metric+"_"+name:value for name,value in stats.items()})
            summaries.append(row)
    return contrasts,pd.DataFrame(summaries)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    args=parser.parse_args()
    result=training_audit(args.results)
    dataset_description(args.results)
    print({"model_scenarios":result["planned_model_scenarios"],"statuses":result["statuses"],"checks_passed":result["artifact_checks_passed"]})

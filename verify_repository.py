"""Check source/data integrity and optionally compare a complete R3 run with log-derived references."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def check_inputs():
    for line in (ROOT / "SHA256SUMS.txt").read_text().splitlines():
        expected, name = line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, f"Checksum mismatch: {name}")
    original = pd.read_csv(ROOT/"data_dengu_2015_2025_FINAL_Original.csv",na_values=["Nan"])
    imputed = pd.read_csv(ROOT/"data_dengu_2015_2025_FINAL_Imputed.csv",na_values=["Nan"])
    require(original.shape==imputed.shape==(130,16), "Unexpected input dimensions")
    require(list(original.columns)==list(imputed.columns), "Input columns differ")
    dates = pd.to_datetime(dict(year=original.Year,month=original.Month,day=1))
    expected = pd.date_range("2015-01-01","2025-10-01",freq="MS")
    require(np.array_equal(dates.to_numpy(),expected.to_numpy()), "Missing, duplicated, or misordered dates")
    require(original[["Year","Month"]].equals(imputed[["Year","Month"]]),"Input dates differ")
    require((int((dates<="2019-08-01").sum()),int(((dates>"2019-08-01")&(dates<="2023-12-01")).sum()),int((dates>"2023-12-01").sum()))==(56,52,22),"Partition mismatch")
    for col in ["PrIndex","CnIndex"]:
        require(original[col].isna().sum()==90 and imputed[col].notna().all(),f"Unexpected missing values: {col}")
        mask=original[col].notna()
        require(np.allclose(original.loc[mask,col],imputed.loc[mask,col],rtol=0,atol=1e-8),f"Observed values altered: {col}")
    other=[c for c in original if c not in ["PrIndex","CnIndex"]]
    pd.testing.assert_frame_equal(original[other],imputed[other])
    print("PASS: hashes, two 130x16 datasets, date alignment, 56/52/22 split, 90 missing months per index and observed-value preservation.")

def compare(actual, reference, keys, tolerances):
    a=pd.read_csv(actual); b=pd.read_csv(reference)
    require(not a.duplicated(keys).any() and not b.duplicated(keys).any(),f"Duplicate keys: {actual}")
    joined=b.merge(a,on=keys,suffixes=("_reference","_actual"),how="left",indicator=True)
    require((joined["_merge"]=="both").all(),f"Missing comparison rows: {actual}")
    failures=[]
    for field, (atol,rtol) in tolerances.items():
        target=joined[f"{field}_reference"]
        result=joined[f"{field}_actual"]
        okay=np.isclose(target,result,atol=atol,rtol=rtol,equal_nan=True) if pd.api.types.is_numeric_dtype(target) else (target==result)
        for _,row in joined.loc[~okay].iterrows():
            failures.append(f"{' / '.join(str(row[k]) for k in keys)}: {field}, reference={row[field+'_reference']}, actual={row[field+'_actual']}")
    if failures:
        for failure in failures: print("DIFFERENCE:",failure)
    else: print(f"PASS: {actual.name}, {len(b)} reference rows")
    return len(failures)

def check_results(out):
    status=json.loads((out/"run_status_R2.json").read_text())
    require(not status.get("quick"),"Quick runs are not publication runs")
    require(int(status["args"]["starts"])==100,"Expected 100 primary starts")
    sections=["primary","legacy_revision","legacy_postprocessing","benchmarks","intervals","nested","structural","estimation","reproduction","interventions","lineages","sequential_intervals","reviewer4_report_assets","report_assets"]
    for section in sections: require(status["sections"].get(section,"").startswith("completed"),f"Incomplete: {section}")
    for name,digest in status["data_hashes"].items():
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,f"Run input mismatch: {name}")
    targets=[ "manuscript_figures/fig3_identifiability.pdf", "supplementary_figures/figC6_feature_importance_hybrid.png","supplementary_figures/figC6_feature_importance_pure.png","revision/D_profiles_all.csv","revision/D_profile_summary.csv","parameter_interval_bounds_audit.csv"]
    for target in targets:
        require((out/target).is_file() and (out/target).stat().st_size>0,f"Missing output: {target}")
    metrics={"R2":(0.005,0),"RMSE":(0.5,0.005),"MAE":(0.5,0.005),"MAPE_%":(0.5,0.005),"n":(0,0)}
    ref=ROOT/"reference_results"
    differences=compare(out/"table_predictive_performance.csv",ref/"author_primary_metrics.csv",["period","model"],metrics)
    differences+=compare(out/"reviewer4/R4_fixed_metrics.csv",ref/"author_reviewer4_fixed_metrics.csv",["period","model"],metrics)
    differences+=compare(out/"table_parameters_primary.csv",ref/"author_primary_parameters.csv",["parameter"],{f:(1e-5,0.005) for f in ["estimate","laplace_lo95","laplace_hi95","bound_lo","bound_hi"]})
    require(differences==0,f"{differences} numerical differences outside tolerances. Review the actual output and environment; do not tune to the reference.")
    print("PASS: full-run completion, key assets and selected numerical results.")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results",type=Path,help="Full R3 output directory, e.g. output_R3")
    args=parser.parse_args()
    check_inputs()
    if args.results is not None: check_results(args.results)

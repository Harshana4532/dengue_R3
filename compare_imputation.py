"""Compare the independently regenerated April imputation with frozen analysis inputs."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--generated", type=Path, default=ROOT / "imputation_results/pr_cn_imputed_complete.csv")
    a = p.parse_args()
    original = pd.read_csv(ROOT / "data_dengu_2015_2025_FINAL_Original.csv", na_values=["Nan"])
    frozen = pd.read_csv(ROOT / "data_dengu_2015_2025_FINAL_Imputed.csv")
    generated = pd.read_csv(a.generated)
    keys = ["Year", "Month"]
    for frame in (original, frozen, generated):
        if frame.duplicated(keys).any():
            raise ValueError("Duplicate month")
    original, frozen, generated = [f.set_index(keys).sort_index() for f in (original, frozen, generated)]
    if not original.index.equals(frozen.index) or not original.index.equals(generated.index):
        raise ValueError("Date mismatch")
    rows = []
    for index in ["PrIndex", "CnIndex"]:
        for group, mask in [("observed", original[index].notna()),("imputed", original[index].isna())]:
            diff = (generated.loc[mask,index] - frozen.loc[mask,index]).to_numpy(float)
            if not np.isfinite(diff).all():
                raise ValueError(f"Missing or nonfinite {index} {group} values")
            rows.append(dict(index=index, subset=group, n=len(diff),
                             mean_absolute_difference=float(np.mean(np.abs(diff))),
                             max_absolute_difference=float(np.max(np.abs(diff))),
                             rmse=float(np.sqrt(np.mean(diff**2))),
                             allclose_at_1e_8=bool(np.all(np.abs(diff)<=1e-8))))
    summary = pd.DataFrame(rows)
    print(summary.to_string(index=False))
    dest = a.generated.parent / "comparison_with_frozen_inputs.csv"
    summary.to_csv(dest,index=False)
    print(f"Comparison saved to {dest}. The frozen analysis datasets were not changed.")

if __name__ == "__main__":
    main()

# Colombo dengue: mechanistic–machine-learning hybrid model

Reproducibility package for **Mechanism-guided machine learning for an open urban dengue system: integrating vector ecology, climate, mobility, and transmission dynamics**, Ecological Modelling manuscript ECOMOD-26-1863.

Authors: S. Dissanayake, M. Rajakaruna, K. Sriprathapan, R. S. Rajakaruna, W. A. P. P. de Silva, and H. Rajakaruna.

The study integrates monthly climate, entomological indices, dengue surveillance, spatial coupling and a process-based SEIRS–SEI model with residual machine learning in Colombo Municipal Council (CMC), Sri Lanka.

## Repository contents

- **DENGUE_R3_COMPLETE_SINGLE_SCRIPT.py:** exact R3 script used in the author's completed run (100 primary optimization starts by default).
- **Imputation_code_19April2026.py:** April imputation analysis; only file paths have been made portable. The unmodified source is in archive/.
- **data_dengu_2015_2025_FINAL_Original.csv:** original 130-month dataset with missing PI/CI.
- **data_dengu_2015_2025_FINAL_Imputed.csv:** supplied final analysis dataset, unchanged.
- **data_dengue_prospective_Nov2025_Jul2026.csv:** nine subsequent case counts transcribed from the R3 constant, for convenient inspection.
- requirements.txt, environment.yml: proposed dependency specification.
- verify_repository.py: input-integrity and optional numerical output verification; compare_imputation.py compares independently generated and supplied index values.
- documentation/: data dictionary, analysis/output guide and public-release checklist.
- reference_results/: author execution log (local path redacted) and selected tables transcribed programmatically from that log.
- SHA256SUMS.txt: integrity hashes of the original R3 script, both inputs and the imputation source/copy.
- CITATION.cff: provisional software citation; update when the manuscript has a DOI.

## 1. Install the environment

Python 3.12 is recommended. From a terminal in the repository directory:

```bash
conda env create -f environment.yml
conda activate dengue_r3_repro
```

Alternatively, in a fresh Python 3.12 environment:

```bash
python -m pip install -r requirements.txt
```

The dependency pins are a proposed reproducibility environment based on prior dependency testing and the R3 header; the full Windows author environment was not supplied. XGBoost is required. Numba provides a fast fallback if no supported C compiler is available.

## 2. Verify the inputs

```bash
python verify_repository.py
```

The check verifies file hashes, date alignment, 56/52/22 split, missing values, and preservation of observed values. It does not fit a statistical model.

## 3. Reproduce the April imputation analysis (separate, optional)

```bash
python Imputation_code_19April2026.py
python compare_imputation.py
```

This reads the original CSV, estimates rainfall-days/PI and PI/CI power-law relations, seasonal patterns and temporal trends, and runs 1,000 stochastic imputation simulations with uncertainty. It writes `imputation_results/pr_cn_imputed_complete.csv` together with figures and tables. The generated file includes diagnostic columns. The comparison script reports agreement with the supplied final analysis CSV for both observed and missing-period rows; it does not overwrite any data.

The frozen final imputed CSV remains the input to the main manuscript model. Re-running older imputation code is not automatically proof of byte-identical reproduction of the supplied final version. Differences can arise from dependency versions, postprocessing or historical workflow differences. See documentation/IMPUTATION_CHECK.md for the packaging check.

## 4. Run the complete R3 manuscript analysis

```bash
python DENGUE_R3_COMPLETE_SINGLE_SCRIPT.py
```

All paths are relative to the script location by default. The full run includes primary analysis, revisions and Reviewer 4 analyses. Default primary starts: 100; sensitivity starts: 3; uncertainty draws: 2,000; bootstrap: 200; recovery: 50. The author's supplied console log records completion in approximately 44 minutes; elapsed time depends on hardware and numerical backend. A compiler is optional if Numba works.

For Spyder: open the script in the configured environment and press F5. To display figures in the Plots pane, set the command-line argument `--show-plots`.

For a minimal setup check (not publication output):

```bash
python DENGUE_R3_COMPLETE_SINGLE_SCRIPT.py --quick --sections benchmarks --out output_R3_smoke
```

Full output is saved under output_R3/; it separates manuscript_figures/ and supplementary_figures/, with legacy figures/diagnostics and Reviewer 4 files kept separately. See documentation/MODEL_AND_OUTPUTS.md.

## 5. Check regenerated results against the author's R3 execution

```bash
python verify_repository.py --results output_R3
```

Reference CSVs contain printed values, not a newly executed analysis or the author's complete output directory. The verifier checks selected numerical outputs against the author run, using explicit tolerances to account for printing precision and dependency variation. Full-run status and key figure/interval files are also checked.


## Scope and limitations

The split is Jan 2015–Aug 2019 (56 months), Sep 2019–Dec 2023 (52 months), and Jan 2024–Oct 2025 (22 months). Nov 2025–Jul 2026 is the nine-month prospective comparison. Observed future covariates are a conditional evaluation, not a fully real-time forecast; compare with the climatological and re-estimated nested experiments separately.

Parameters have Laplace and genuine reoptimized likelihood/MAP profiles with diagnostic flags. MAP thresholds are not conventional frequentist CIs. The legacy code includes a historical 68-month LR calculation and an unrestricted observation-scale search bound; the additional Reviewer 4 results should be used for the December interpretation. Premise/container raw cross-tabs are absent; the author log reports two missing archival figure assets (A1/A2). The complete manuscript LaTeX and the full author-run output directory were not provided, so compiling an exact final manuscript PDF or inspecting every reference result is outside this package. All available core analysis inputs and code are included.

## Citation and release

Use CITATION.cff and cite the accompanying manuscript; add the final repository release and DOI when available. The packager has not granted a license for code or data. Confirm distribution permission and choose licenses with the authors before making the repository public; see documentation/RELEASE_CHECKLIST.md.

# Model reproduction results

## Clean-workspace reproduction completed

A fresh extraction of the supplied original Version 4 dataset archive was used to rerun the preprocessing, split-generation and downstream model stages. All 45 expected model fits completed. The regenerated prepared dataset had 80,174 rows and 153 columns. Its values agreed with the original benchmark reference within absolute tolerance `1e-12`, with a maximum absolute numeric difference of `3.3306690738754696e-16`; the CSV byte hashes differed.

All 30 target × split × partition assignment sets matched the supplied reference assignments on source-row indices and student identifiers. The regenerated assignments comprised 992,085 rows.

The downstream outputs matched the supplied saved reference outputs exactly after canonical sorting: 45 model metric rows (excluding runtime), 596,106 held-out prediction rows and 1,431 subgroup-metric rows. Runtime measurements were excluded from the comparison.

## Execution environment qualification

The fresh execution used Python 3.13.5, NumPy 2.3.5, pandas 2.2.3 and scikit-learn 1.8.0 on Linux x86_64. The recorded reference environment is Python 3.13.18, NumPy 2.1.3, pandas 2.2.3 and scikit-learn 1.6.1. The exact recorded package versions could not be installed in this environment because network access to the package index was unavailable. The observed exact output match is reported transparently; the original pinned environment is not claimed to have been recreated.

## Scope of publicly available materials

The raw source dataset archive, regenerated prepared dataset, row-level split assignments and held-out predictions were used only in a temporary analysis environment and are not redistributed in this public package. The two supplementary archives are also withheld because they contain record-level linkage information. Aggregate results suitable for public reporting remain included.

## Previously recorded results and comparison scope

The original archived run also records 45 completed fits, 596,106 held-out prediction rows, 992,085 row-level split assignments and 1,431 subgroup-performance records. The new clean-workspace execution now independently verifies these counts and the deterministic model outputs against the supplied supplementary references.

## Scientific limitations

These computational checks do not establish prospective validity, temporal independence, fairness certification, inferential bootstrap coverage or portability to arbitrary computational environments. Subgroup gaps remain descriptive and should not be interpreted as causal effects or as a fairness certification.

## Supporting records

See `04_verification/COMPUTATIONAL_REPRODUCTION_REPORT.md`, `04_verification/clean_workspace_reproduction_report.json`, `04_verification/clean_workspace_reference_comparison.json`, `04_verification/clean_workspace_prepared_value_comparison.json`, and `04_verification/clean_workspace_environment_manifest.json`.

## Interpretation of the Preserved Original Random Forest Metrics


The file `performance_metrics_500_tree.json` preserves the performance values recorded by the original benchmark implementation for the `original` and `final` dataset representations using a 500-tree Random Forest classifier.

Inspection of the corresponding preserved implementation (`bias_preservation_original.py`) establishes that this evaluation was conducted without cross-validation or a held-out test set. For each dataset representation and target, the classifier was fitted on the available feature matrix and then used to predict on that same matrix. Accuracy, weighted precision and weighted recall were calculated from those in-sample predictions.

These values are therefore **training-set resubstitution metrics**. They must not be interpreted as estimates of performance on unseen students, independent test-set performance, or evidence of generalisation. The presence of a `StratifiedKFold` import in the source file does not change this interpretation: the reported metric-generation section is explicitly labelled "No cross-validation" and does not use that splitter.

The labels `original` and `final` identify the two dataset representations evaluated by the original implementation. They do not identify training and testing partitions.

The original JSON and source implementation are retained unchanged for provenance. These historical in-sample metrics are distinct from the student-grouped model reconstruction documented in the main release. The latter uses student-level grouping and is the relevant analysis for assessing performance on held-out students.

No attempt has been made to recalculate, replace, or reinterpret the original numerical values as independent predictive-performance estimates.

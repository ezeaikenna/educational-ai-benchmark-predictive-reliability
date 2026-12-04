# Reproduction evidence status and access boundary

Release date: 3 December 2026

## Clean-workspace Linux execution

The clean-workspace execution is documented in `clean_workspace_reproduction_report.json`, `clean_workspace_reference_comparison.json`, `clean_workspace_prepared_value_comparison.json`, and `clean_workspace_environment_manifest.json`. It completed 45 model fits. The comparison report records exact equality for 45 deterministic model-metric rows (runtime excluded), 596,106 held-out prediction rows, and 1,431 subgroup rows after alignment. All 30 target/split/partition assignment sets matched exactly. The regenerated prepared dataset was not byte-identical to its reference: 170,124 numeric cells had nonzero round-off differences, the maximum absolute difference was 3.3306690734694696e-16, and all compared values were within 1e-12.

## Required comparison inputs not redistributed

The execution used the public Version 4 source dataset and these exact supplementary reference archives, which are withheld because they contain record-level materials with persistent linkage fields:

- `step7b_sensitive_exclusion_corrected_v2(1).zip` — SHA-256 `e42901a15579a7c0b91bb4c7977cd8bb16abbca27cafeede121824885d2865e7`
- `step7b_resumable_reproduction_outputs.zip` — SHA-256 `79add71701feb60afa96371948ef6ee1a180fd6b7635194fa43d0d58f414511c`

The source dataset is available from https://doi.org/10.5281/zenodo.17592007 and is not duplicated here. A reader without authorised access to the two exact supplementary archives can rerun the public code, but cannot repeat the archived reference-output comparison using the same reference inputs. Do not substitute newly generated outputs and label them archived references.

## Separate Windows execution

A separate Windows downstream execution is reported by the author as completing 45 fits and reproducing split assignments and record-aligned outputs within tolerance. However, a separate execution record, complete command record and run-specific comparison report were unavailable in this deposit. The Windows result is therefore reported but cannot be independently verified from the materials provided. 

## Interpretation

The clean-workspace Linux, recorded pinned-reference Linux, raw-to-prepared verification, and separately reported Windows runs are distinct executions. Their environments and evidence scopes must not be collapsed into a single run. Exact deterministic downstream-output equality does not imply byte-identical prepared files, inferential bootstrap validity, prospective validity, or universal cross-platform portability.




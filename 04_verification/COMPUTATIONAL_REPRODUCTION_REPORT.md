# End-to-end reproduction results in a fresh computational environment

## Outcome

A complete execution was performed from the supplied original `students-dataset.zip` archive in a fresh extraction workspace. The preprocessing stage, split regeneration and all 45 downstream model fits completed. The run used the two exact supplementary archives identified below for comparison with the saved split assignments and model outputs.

## Input archive identity

| Input | SHA-256 |
|---|---|
| `students-dataset.zip` | `8144c308a65f8c57a6d5ee00933a27beda329c78b0c053a63feed81952c91949` |
| `step7b_sensitive_exclusion_corrected_v2(1).zip` | `e42901a15579a7c0b91bb4c7977cd8bb16abbca27cafeede121824885d2865e7` |
| `step7b_resumable_reproduction_outputs.zip` | `79add71701feb60afa96371948ef6ee1a180fd6b7635194fa43d0d58f414511c` |

The source dataset archive was supplied by the study author and is not redistributed in this deposit. Its SHA-256 above identifies the exact archive used for this execution; it is not represented as a checksum published by the source Zenodo record.

## Preprocessing reconstruction

- Raw source CSV SHA-256: `49653fc6999f1159b945f20c1b0491ecef631e7b96e88135f55132f2bf76a45c`.
- Prepared dataset shape: **80,174 rows × 153 columns**.
- Original benchmark reference SHA-256: `9ec9441279b302c60df6f04046734693efa3a52f65425c0e4c68b12ca43c96fe`.
- Regenerated prepared dataset SHA-256: `aa7412f148c14c69fe40577e2fdec4ccf8a341bf065c742a97de4e2803664a05`.
- The CSV files are **not byte-identical**.
- Parsed values agree within absolute tolerance `1e-12`; 170,124 numeric cells showed nonzero floating-point differences, with maximum absolute difference `3.3306690738754696e-16`. No compared column exceeded the tolerance.

The original reference file was preserved before preprocessing because the upstream procedure writes to `benchmark/dataset.csv`. Its SHA-256 value was checked before execution, and the preserved reference was used for comparison. This ensured that the regenerated dataset was compared with the original reference rather than with a file overwritten during preprocessing.

## Split-assignment verification

The run regenerated **992,085** split-assignment rows. All **30** target × split × partition sets (three targets, five splits, train/test partitions) matched the supplied reference assignments on source-row indices and student identifiers. Train/test student overlap was zero in the checked partitions.

## Downstream model reproduction

All **45 of 45** model fits completed (three targets × five splits × three predictor configurations). Comparison with the supplied saved outputs produced the following results after canonical sorting by identifying keys:

| Output | Reproduced rows | Comparison |
|---|---:|---|
| Model metric rows (runtime excluded) | 45 | Exact match |
| Held-out prediction rows | 596,106 | Exact match |
| Subgroup metric rows | 1,431 | Exact match |

The comparison is based on the actual generated values and columns. Runtime measurements were excluded because execution time is environment-dependent. The row-level predictions and split assignments are not included in this public package.

## Execution environment and qualification

The available execution environment was Python 3.13.5, NumPy 2.3.5, pandas 2.2.3 and scikit-learn 1.8.0 on Linux x86_64. The archived reference environment records Python 3.13.18, NumPy 2.1.3, pandas 2.2.3 and scikit-learn 1.6.1. The pinned reference versions could not be installed in this execution environment because package-index network access was unavailable. The exact agreement of the deterministic outputs is therefore an observed cross-version result, not evidence that the original pinned environment was recreated.

## Privacy and publicly available materials

The source archive, regenerated prepared dataset, regenerated row-level split assignments and held-out predictions were used only in a temporary analysis environment. They are not included in this public deposit. The public deposit contains aggregate metrics, subgroup summaries meeting the stated reporting threshold, file-integrity information, comparison results and the computational reproduction report. The two supplementary archives are also not redistributed because they contain record-level linkage data.

## Reproduction limits

This run demonstrates that the documented workflow can be executed from the supplied source archive in a clean extraction workspace and that its deterministic outputs match the supplied references. It does not establish prospective validity, temporal independence, fairness certification, inferential bootstrap coverage or portability to arbitrary computational environments.

## Computational results files

- `clean_workspace_reproduction_report.json`
- `clean_workspace_prepared_value_comparison.json`
- `clean_workspace_reference_comparison.json`
- `clean_workspace_environment_manifest.json`

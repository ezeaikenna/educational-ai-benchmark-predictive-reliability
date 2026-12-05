# Educational AI Benchmark: Predictive Reliability and Subgroup Performance

Public computational research materials accompanying the study *Auditing Predictive Reliability and Subgroup Performance in a Public Educational AI Benchmark*.

This repository contains the preserved benchmark implementation, preprocessing reconstruction, student-grouped model-analysis code, aggregate results, computational environment descriptions, and supporting comparison records. **It does not contain the journal manuscript, supplementary information, confidential author and editorial materials.** The journal manuscript and confidential author information are distributed separately and are not part of this public research repository.

## Source dataset

The source data are *Unfair Inequality in Education: A Benchmark for AI-Fairness Research* (Version 4), available at https://doi.org/10.5281/zenodo.17592007. The source dataset archive is not duplicated here and must be obtained from that record.

## Repository contents

- `01_original_implementation/`: preserved original implementation and previously reported model-performance results.
- `02_preprocessing_reconstruction/`: preprocessing code, environment records, and comparison results. Prepared record-level data are not redistributed.
- `03_student_grouped_model_reconstruction/`: model-analysis code, configuration, aggregate performance results, subgroup summaries, and aggregate partition information. Record-level predictions and student-level partition assignments are not redistributed.
- `04_verification/`: computational comparison reports, environment descriptions, and supplementary aggregate tables.
- `third_party/upstream_benchmark_source_v4/`: upstream source snapshot, licence information, and provenance. Saved notebook outputs containing record-level tables were cleared before redistribution.
- `tools/verify_checksums.py`: utility for checking the release manifests.
- `CITATION.cff`: citation metadata.
- `LICENSE_AND_ATTRIBUTION.md`: component-level attribution and licensing information.
- `DATA_AND_PRIVACY_STATEMENT.md`: description of excluded data and responsible-use boundaries.
- `ENVIRONMENT_AND_REPRODUCTION.md`: software environments and instructions for repeating the analyses.

## Reproduction scope

The documented student-grouped analysis comprises 45 model fits across three targets, three predictor configurations, and five splits. The retained comparison evidence covers 596,106 held-out prediction rows, 1,431 subgroup-performance rows, and 992,085 partition-assignment rows. These record-level files are not included in this public release. The clean-workspace Linux comparison found exact agreement for deterministic downstream outputs after record alignment; runtime was excluded. The regenerated prepared dataset was numerically equivalent to its reference within an absolute tolerance of `1e-12`, but was not byte-for-byte identical. Full details and qualifications are provided in `04_verification/COMPUTATIONAL_REPRODUCTION_REPORT.md`.

The Windows execution was reported by the author, but its results cannot be independently verified because a separate execution record was unavailable. The Linux and Windows executions, preprocessing comparison, and earlier recorded evaluation are distinct runs and should not be treated as one computational environment.

The two exact supplementary reference archives used for the retained comparisons are not redistributed because they contain record-level materials with persistent linkage fields. Their names, checksums, and access conditions are documented in `04_verification/SUPPLEMENTARY_INPUTS_AND_ACCESS.md`. Without authorised access to those exact inputs, a reader can run the public code but cannot repeat the archived reference-output comparison using the same inputs.

## Scientific limitations

The analyses do not establish prospective validity, temporal independence, fairness certification, inferential bootstrap coverage, or portability to arbitrary computational environments. Subgroup gaps are descriptive and should not be interpreted as causal effects or as fairness certification.

## Data protection

Prepared record-level data, held-out predictions, student-level partition assignments, and files containing persistent linkage fields are excluded. This is a precautionary data-protection decision, not a legal determination about the permissions granted by the original data providers. Do not attempt to identify individual students from the source data or derived materials.

## Licensing and attribution

This is a mixed-content release. The upstream source snapshot retains its Apache License 2.0 notices. The source dataset is identified by its source record as CC BY 4.0. The MIT licence applies only to the first-party software files expressly listed in `LICENSE_AND_ATTRIBUTION.md` and `LICENSE_FIRST_PARTY_MIT.txt`. Do not assume one licence applies to the entire release.

## Citation

Please cite the accompanying study when using these materials and cite the source dataset: Giovanelli, J., Magnini, M., Ciatto, G., Marrero, A. S., Borghesi, A., Marrero, G. A., & Calegari, R. (2025). *Unfair Inequality in Education: A Benchmark for AI-Fairness Research* (Version 4). Zenodo. https://doi.org/10.5281/zenodo.17592007

## Verify release files

From the release root, run:

```bash
python tools/verify_checksums.py --manifest both
```

## Important distinction: original implementation metrics

The near-perfect metrics preserved under `01_original_implementation/` are in-sample resubstitution results from the original implementation, not held-out or cross-validated performance. They must not be interpreted as estimates of generalisation to unseen students. See `01_original_implementation/README.md` and `MODEL_REPRODUCTION_RESULTS.md` for the evaluation details and distinction from the student-grouped reconstruction.

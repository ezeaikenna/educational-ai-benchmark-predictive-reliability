# Licensing and attribution

## Source dataset

The source dataset *Unfair Inequality in Education: A Benchmark for AI-Fairness Research* (Zenodo, Version 4) is identified by its source record as available under Creative Commons Attribution 4.0 International (CC BY 4.0). Cite the dataset and retain appropriate attribution when using dataset-derived material:

https://doi.org/10.5281/zenodo.17592007

## Original benchmark source code

The preserved third-party source snapshot includes its upstream Apache License 2.0 notice at `third_party/upstream_benchmark_source_v4/LICENSE`. Retain that licence and the original notices when using the upstream source files. Several files under `01_original_implementation/` and `02_preprocessing_reconstruction/` are byte-identical copies of upstream source files and remain under the upstream rights and notices, not the first-party MIT grant.

## First-party reconstruction software

The MIT License in `LICENSE_FIRST_PARTY_MIT.txt` applies only to these first-party software files:

- `02_preprocessing_reconstruction/pre_processing_reconstruction.py`
- `03_student_grouped_model_reconstruction/reproduce_student_grouped_models.py`
- `03_student_grouped_model_reconstruction/student_grouped_model_reproduction.ipynb`
- `tools/verify_checksums.py`

The copyright notice identifies Leonard Ikenna Ezea (2026). The MIT grant does not extend to the upstream snapshot, byte-identical upstream copies, the source dataset, or any data, metrics, reports, and other research outputs.

## Mixed-content deposit

This deposit contains components with different rights and attribution conditions. Do not assume that one component's licence applies to the entire deposit. The MIT licence is deliberately scoped to the first-party software listed above; the upstream Apache 2.0 and dataset CC BY 4.0 terms remain separate.

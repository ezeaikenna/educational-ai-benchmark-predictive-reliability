# Environment and reproduction guide

This deposit preserves the source modules, scripts, notebooks, aggregate outputs and manifests used in the documented analyses. The original source dataset archive is not included and must be downloaded separately from the source Zenodo record. The downstream model reproduction and its comparison scope are summarised in `MODEL_REPRODUCTION_RESULTS.md`. A clean-workspace end-to-end execution has now been completed using the supplied original Version 4 source archive and both supplementary reference archives. The actual run, environment difference, prepared-data tolerance comparison, split verification and model-output comparison are documented in `04_verification/COMPUTATIONAL_REPRODUCTION_REPORT.md`. This was a fresh extraction workspace, not a recreation of the exact pinned reference environment.

## 1. Dataset and source-code provenance

- Source dataset: https://doi.org/10.5281/zenodo.17592007 (Version 4).
- Exact `students-dataset.zip` archive used in the clean-workspace run: SHA-256 `8144c308a65f8c57a6d5ee00933a27beda329c78b0c053a63feed81952c91949`. This is the hash of the supplied archive used for this run, not a checksum asserted to be published by Zenodo.
- The source-code locations and file hashes for the preserved upstream source snapshot are recorded in `third_party/upstream_benchmark_source_v4/SOURCE_SNAPSHOT_PROVENANCE.json`.
- The required original `src/` modules are included under `third_party/upstream_benchmark_source_v4/src/`.
- The source snapshot was extracted from the source dataset payload preserved for this study. The SHA-256 identifier for the preserved source archive and the hashes of the included files are recorded in the source and file information record.
- No upstream Git commit SHA is claimed because the precise matching commit was not established.

The source dataset archive itself is not redistributed. Download it from the source Zenodo record. The checksum manifests in this deposit cover files included in this package; they do not provide a verified checksum for the separately downloaded source dataset archive. If the source record supplies an archive checksum, compare the downloaded file with that value. Otherwise, calculate and record the archive's SHA-256 locally before extraction. The recorded identifier for the preserved source archive is distinct from the checksum of the source dataset archive downloaded separately.

The included `raw_data/`, `res/` and `benchmark/` package initialisers provide import-path scaffolding only; they do not contain all source CSV and metadata payloads. Extract the downloaded source dataset payload into the snapshot root, or configure the scripts to use an equivalent verified extraction, before executing preprocessing.

## 2. Third-party source setup

The included source tree resolves imports such as `src.pre_processing.family_questionnaire`, `src.pre_processing.macros`, `src.pre_processing.principal_questionnaire`, `src.pre_processing.student_questionnaire`, `src.pre_processing.teacher_questionnaire`, `src.pre_processing.utils` and `src.stats.missing_values_stats`.

For preprocessing, set `PYTHONPATH` to `third_party/upstream_benchmark_source_v4`, the directory containing `src/`. The upstream Dockerfile and unpinned requirements file are preserved beside that source tree as setup references; they are not lockfiles for the later reconstruction environments.

POSIX shell:

```bash
export PYTHONPATH="$PWD/third_party/upstream_benchmark_source_v4:$PYTHONPATH"
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "$PWD/third_party/upstream_benchmark_source_v4;$env:PYTHONPATH"
```

Run commands from the repository root and follow the paths specified in the individual scripts and notebooks. The original raw dataset and expected directory hierarchy must be prepared separately.

## 3. Recorded environments

### Raw-to-prepared preprocessing reconstruction

Recorded environment: Python 3.13.18, NumPy 2.4.6, pandas 2.2.3, Linux x86_64. `requirements-preprocessing-recorded.txt` lists recorded direct dependencies; it is not a complete lockfile.

### Downstream student-grouped model reconstruction

Recorded environment: Python 3.13.18, NumPy 2.1.3, pandas 2.2.3, scikit-learn 1.6.1, Linux x86_64. See `requirements-model-recorded.txt`.

### Original benchmark source environment

The source payload includes its own Dockerfile and unpinned requirements file. These are preserved in the third-party snapshot and are not an exact record of the later reconstruction environments.

### Original implementation inspection

Exact versions for all direct packages were not recorded. `requirements-original-inspection-unpinned.txt` therefore does not assign unverified versions.

## 4. Inputs required by the downstream model workflow

The notebook in `03_student_grouped_model_reconstruction/` is written for Google Colab. Its companion runner is included in this deposit, but three input archives required by the documented comparison workflow are not included:

- `students-dataset.zip`: obtain the source dataset payload from https://doi.org/10.5281/zenodo.17592007 (Version 4).
- `step7b_sensitive_exclusion_corrected_v2.zip`: the supplementary student-grouped split-assignment input; obtain the exact study archive from the study author.
- `step7b_resumable_reproduction_outputs.zip`: the supplementary reference-output archive; obtain the exact study archive from the study author.

The two supplementary archives were supplied to the study author, inspected and used for the clean-workspace reproduction and reference comparisons. They are not redistributed because they contain record-level files with persistent linkage fields. Their exact SHA-256 hashes, contents relevant to the release decision, and access conditions are recorded in `04_verification/SUPPLEMENTARY_INPUTS_AND_ACCESS.md`. An authorised notebook user who needs the archived comparisons must request the exact inputs from the study author, subject to applicable data-governance requirements. Aggregate tables meeting the stated subgroup reporting threshold are included under `04_verification/supplementary_aggregate_outputs/`; the accompanying provenance record identifies the files included and withheld. Newly generated assignments or comparison results should not be described as the archived reference files. The original source dataset must still be downloaded separately. A clean-workspace end-to-end rerun from the supplied source archive has now been completed. The exact source archive SHA-256 used, environment details and comparison results are recorded in `04_verification/COMPUTATIONAL_REPRODUCTION_REPORT.md`. This is not a claim that the execution environment exactly matched the archived pinned environment.

## 5. Reproduction stages

1. Download the source dataset archive from Zenodo and verify its hash where an authoritative checksum is available.
2. Verify the included source snapshot using `SOURCE_SNAPSHOT_PROVENANCE.json`.
3. Create separate environments for preprocessing and downstream modelling.
4. Set `PYTHONPATH` to the included third-party snapshot directory for preprocessing.
5. Run preprocessing only after the source dataset and expected input directory structure are available.
6. Run downstream modelling using the prepared dataset and inputs specified in the runner and configuration.
7. Compare regenerated outputs with archived reference outputs using the stated tolerance. Numerical equivalence is not byte identity.
8. Record the operating system, Python and dependency versions, commands, input/output hashes, timestamps and exit codes for any subsequent run.

## 6. Recorded reproduction results

The clean-workspace run independently regenerated 992,085 row-level split assignments and verified all 30 target/split/partition sets against the supplied reference assignments. It completed all 45 model fits; the 45 deterministic metric rows (runtime excluded), 596,106 held-out predictions and 1,431 subgroup-metric rows matched the supplied reference outputs exactly. The row-level prepared dataset, held-out predictions and split assignments are intentionally excluded from this public deposit because they retain persistent linkage fields. The prepared dataset values agreed within an absolute tolerance of `1e-12`, but its CSV byte hash differed from the reference. See `04_verification/COMPUTATIONAL_REPRODUCTION_REPORT.md`, `MODEL_REPRODUCTION_RESULTS.md` and `DATA_AND_PRIVACY_STATEMENT.md`.

## 7. Data and identifier handling

The prepared row-level dataset, held-out prediction records and split-assignment records are not included in this public deposit. Before running the workflow, obtain the source data under its applicable terms and regenerate the required prepared data and split assignments locally. The excluded derived files contain persistent record-linkage fields; see `DATA_AND_PRIVACY_STATEMENT.md`.

Do not attempt re-identification or combine these fields with external identifying information. The source dataset is publicly available under CC BY 4.0, but this alone does not settle every institutional or privacy-governance consideration for redistribution of derived files. This deposit discloses the fields but does not certify unrestricted redistribution permission.

## 8. Licensing boundaries

The included original benchmark source snapshot carries its upstream Apache License 2.0 notice. The source dataset is identified as CC BY 4.0. These licences do not automatically license separately authored reconstruction scripts or every derived output. The first-party reconstruction scripts and notebook listed in `LICENSE_FIRST_PARTY_MIT.txt` are released under that scoped MIT licence. The upstream source snapshot and byte-identical upstream copies remain under their original notices. See `LICENSE_AND_ATTRIBUTION.md` for component-level attribution and rights distinctions.

## 9. Scientific limitations

The documented analyses do not establish prospective validity, temporal independence, fairness certification or inferential bootstrap coverage. The completed clean-workspace run matched deterministic reference outputs under an environment with different NumPy and scikit-learn versions; this does not establish portability to arbitrary computational environments.


## 6. Corrected release package and execution separation

The public release excludes `.venv-reproduction/`. It is a local, machine-specific virtual environment containing Windows compiled extensions and bytecode, not a portable environment specification. The included PowerShell runner creates the environment when required and installs its combined-run dependencies. The recorded pinned-reference requirements and the combined clean-workspace run dependencies describe different environments and should be treated separately.

The following executions are distinct:

| Execution | Platform | Python | NumPy | pandas | scikit-learn |
|---|---|---|---|---|---|
| Raw-to-prepared verification | Linux | 3.13.18 | 2.4.6 | 2.2.3 | Not applicable |
| Recorded downstream reference run | Linux | 3.13.18 | 2.1.3 | 2.2.3 | 1.6.1 |
| Clean-workspace downstream run (29 Nov 2026) | Linux | 3.13.5 | 2.3.5 | 2.2.3 | 1.8.0 |
| Separate downstream run reported in manuscript | Windows | 3.13.16 | 2.3.5 | 2.2.3 | 1.8.0 |

The clean-workspace Linux run completed preprocessing, regenerated 992,085 split assignments, completed 45 model fits, and matched 45 deterministic metric rows (runtime excluded), 596,106 held-out prediction rows and 1,431 subgroup rows exactly against the supplied reference outputs. It did not recreate the pinned downstream reference environment. The Windows execution is reported by the author, but its results cannot be independently verified because a separate execution record was unavailable in this deposit.

The consolidated supplementary tables are in `SUPPLEMENTARY_INFORMATION.docx`. The full aggregate disparity and paired-difference outputs remain under `04_verification/supplementary_aggregate_outputs/`.

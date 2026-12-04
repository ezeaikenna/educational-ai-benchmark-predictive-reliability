# Data and privacy statement

## Source dataset

The analyses use the public dataset *Unfair Inequality in Education: A Benchmark for AI-Fairness Research* (Zenodo, Version 4), available at https://doi.org/10.5281/zenodo.17592007. The original source dataset archive is not duplicated in this deposit and must be obtained from that record.

## Record-level derived files excluded from this public deposit

Three record-level CSV files used in the documented workflow have been intentionally excluded from this public package because they retain persistent identifiers or linkage fields:

- `02_preprocessing_reconstruction/regenerated_final.csv` contained `id_questionnaire`, `id_student_original`, `id_year`, `id_grade`, `id_class_group`, `id_school`, `id_student_16_19` and `id_school_16_19`. Student and questionnaire identifiers support record linkage; year, grade, class-group and school codes provide grouping/context information.
- `03_student_grouped_model_reconstruction/heldout_predictions_by_record.csv` contained `student_id` and `source_row_index`.
- `03_student_grouped_model_reconstruction/split_assignments_by_record.csv` contained `student_id` and `source_row_index`.

The aggregate model metrics, subgroup-performance summaries, split-level summaries and comparison reports are retained where they do not contain the excluded row-level identifiers.

## Responsible use and redistribution

Do not attempt to identify any student or combine source or derived information with external identifying information. The source dataset's public availability and CC BY 4.0 designation do not, by themselves, resolve every institutional or privacy-governance consideration for redistribution of derived record-level files. Exclusion from this deposit is a precautionary publication choice pending appropriate governance and permission review; it is not a legal determination about the source data or a certification that the excluded files may be redistributed elsewhere. Any future release of record-level derived data should be assessed against the source terms and applicable institutional and data-governance requirements.


## Supplementary archives reviewed for this release

Two supplementary archives were supplied separately by the study author and inspected before this release. They contained useful aggregate comparison outputs as well as record-level files. Four aggregate tables without record-level identifiers or sparse subgroup/class cells are included under `04_verification/supplementary_aggregate_outputs/`.

The following record-level files remain excluded:
- `step7b_sensitive_exclusion_corrected_v2/heldout_predictions_by_record.csv` (596,106 rows), which contains student and source-row identifiers together with sensitive-attribute values.
- `step7b_sensitive_exclusion_corrected_v2/split_assignments_by_record.csv` (992,085 rows), which contains student and source-row identifiers.
- `heldout_predictions_recorded result.csv` in the resumable outputs archive (596,106 rows), which contains record-level held-out prediction data and linkage fields.

The class-rate-by-group-and-split table was also withheld because it contains sparse class-support cells. Nine reconstructed subgroup rows with sample sizes below 50 were not added to the public package. The source archive SHA-256 values and file-by-file release decisions are recorded in `04_verification/supplementary_aggregate_outputs/SUPPLEMENTARY_OUTPUTS_PROVENANCE.json`. The supplementary source archives themselves are not embedded in this deposit.


## Reproduction procedure and scope of publicly available materials

A clean-workspace end-to-end reproduction was completed using the supplied source dataset archive and the two supplementary archives. The regenerated row-level prepared dataset, split assignments and held-out predictions were used only in a temporary analysis environment. They are not redistributed in this public deposit. The clean-workspace report records the comparison outcomes without exposing record-level identifiers.

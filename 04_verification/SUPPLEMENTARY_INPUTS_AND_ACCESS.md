# Supplementary reproduction inputs and access

This public deposit contains aggregate tables that meet the stated subgroup reporting threshold and were derived from two supplementary archives supplied to the study author. The original archives are **not included** because they contain record-level prediction or split-assignment data with persistent linkage fields. The aggregate tables retained in this deposit are listed in `04_verification/supplementary_aggregate_outputs/SUPPLEMENTARY_OUTPUTS_PROVENANCE.json`.

## Exact supplementary archives

| Archive | SHA-256 | Public-release decision |
|---|---|---|
| `step7b_sensitive_exclusion_corrected_v2(1).zip` | `e42901a15579a7c0b91bb4c7977cd8bb16abbca27cafeede121824885d2865e7` | Not redistributed; contains 596,106 held-out prediction rows and 992,085 split-assignment rows with record-level linkage fields, plus sparse subgroup/class-support details |
| `step7b_resumable_reproduction_outputs.zip` | `79add71701feb60afa96371948ef6ee1a180fd6b7635194fa43d0d58f414511c` | Not redistributed; contains 596,106 held-out prediction rows and execution records |

Researchers who need to repeat the archived reference comparisons may request the exact supplementary inputs from the study author. Any provision is subject to applicable data-governance, privacy and institutional requirements. The archive hashes above allow an authorised recipient to verify that a supplied copy is the same source archive inspected for this release.

## Other required input

The original source dataset archive, `students-dataset.zip` (Zenodo Version 4), must be downloaded separately from https://doi.org/10.5281/zenodo.17592007. It is not included in this deposit. A clean-workspace end-to-end execution has now been completed by the study author using the exact source dataset archive and both supplementary archives. The source archive SHA-256 and full run evidence are recorded in `COMPUTATIONAL_REPRODUCTION_REPORT.md`. The supplementary archives remain withheld from public release because of record-level linkage fields; their hashes allow authorised recipients to verify copies supplied by the study author.

## Scope of publicly available materials

The two supplementary archives are not included in this public deposit because they contain record-level prediction or split-assignment data with persistent linkage fields. Only aggregate outputs meeting the stated reporting threshold are made public. The aggregate tables should not be used to infer or reconstruct withheld record-level rows.


See `COMPUTATIONAL_EVIDENCE_SCOPE.md` for the consolidated distinction between exact downstream-output matches, tolerance-based prepared-data comparisons, withheld comparison inputs, and the separately reported Windows execution.


## Reasoned request procedure

A request should identify (1) the research question and why the exact archived references are needed, (2) which of the two archives is requested, (3) the proposed analyses, (4) who will access the files, (5) secure storage, access-control and retention/deletion arrangements, and (6) applicable institutional ethics approval or a documented exemption. Requests should be directed to the study author through the institutional contact channel associated with the article. No email address is reproduced here because a verified contact address was not included in the supplied release materials. The study author must assess each request under applicable data-governance, privacy and institutional requirements; access is not guaranteed. A recipient should verify the supplied archive against the SHA-256 value above before use.

The public package does not provide the withheld record-level archives and does not imply that a request will be approved. The aggregate outputs meeting the stated reporting threshold are the public alternative for readers who do not have authorised access.

# Original benchmark source snapshot (Zenodo Version 4 payload)

This directory contains the original benchmark `src/` tree and its accompanying
`Dockerfile`, `requirements.txt`, `README.md`, and Apache 2.0 licence, extracted
from the `students-dataset` source payload preserved in the archived source-evidence package.

- Dataset record: https://doi.org/10.5281/zenodo.17592007
- Evidence archive: `the archived source-evidence package`
- Evidence archive SHA-256: `e4df84d88301551f67532fdb3fd9bd7297021147a84f3d9dc788ececefa11153`
- File-level hashes: `SOURCE_SNAPSHOT_PROVENANCE.json`

The source article and Zenodo metadata identify related upstream GitHub code
locations. These URLs are recorded in the provenance JSON. This snapshot is
tied to the archived Zenodo source payload, **not to a claimed Git commit**.
The commit SHA was not independently established and is intentionally not
invented. The files in this directory are third-party source code, not code
authored by the present study's author. Retain this Apache License 2.0 file
and the original copyright/attribution notices.

The small `raw_data/`, `res/`, and `benchmark/` `__init__.py` files are included
only as package-path scaffolding. The source dataset CSVs and full metadata folders
are intentionally not duplicated; download and extract the public source dataset
archive before running preprocessing.


## Redistribution sanitisation in the accompanying research deposit

The upstream notebook source code is preserved, but saved notebook outputs and code-cell execution counters have been cleared in this redistributed snapshot. The pre-existing saved outputs included rendered record-level tables with the `id_student` linkage field (and related questionnaire/administrative variables). They were therefore not retained in this public research deposit. This is a privacy-protective redistribution change, not a claim that the upstream authors' original notebooks were output-free. The upstream source code, licence, copyright notices and attribution are retained. Re-running notebooks requires obtaining the source dataset separately and should be performed only under appropriate data-access and governance conditions.

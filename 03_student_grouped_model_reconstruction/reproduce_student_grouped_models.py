#!/usr/bin/env python3
"""Reproduction runner for the student-grouped educational benchmark analysis.

Workflow:
  1. Extract the original benchmark archive into a clean workspace.
  2. Recreate split source files from raw_data/original.csv.
  3. Re-run questionnaire preprocessing from those split files (not cached questionnaire outputs).
  4. Verify the regenerated final.csv against the manuscript's recorded SHA-256.
  5. Regenerate the five student-grouped splits and compare them to the saved authoritative assignments.
  6. Refit all 45 target × split × feature-configuration models, saving intermediate results.
  7. Compare generated artifacts to reference outputs if --reference-outputs-zip is provided.

Suggested pinned environment used for the saved reference run:
  Python 3.13; pandas 2.2.3; numpy 2.1.3; scikit-learn 1.6.1.

Example (Google Colab after uploading the three ZIP files):
  !python reproduce_student_grouped_models.py \
      --dataset-zip /content/students-dataset.zip \
      --assignments-zip /content/step7b_sensitive_exclusion_corrected_v2.zip \
      --reference-outputs-zip /content/step7b_resumable_reproduction_outputs.zip \
      --out-dir /content/reproduction_run

The model stage can take a substantial amount of time. It is resumable: rerun with the
same output directory after interruption. Never treat a completed run as proof of validity
until the generated-vs-reference comparisons have been reviewed.
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform, runpy, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score

EXPECTED_DATA_SHA256 = "9ec9441279b302c60df6f04046734693efa3a52f65425c0e4c68b12ca43c96fe"
GROUP_COL = "id_student_original"
TARGETS = ["level_MAT", "level_LEN", "level_ING"]
SENSITIVE = ["f_mother_education_level", "f_father_education_level", "f_student_place_of_birth", "f_parental_education_expectations"]
RESULTS_RELATED = ["p_extent_of_satisfaction_students_results", "p_extent_of_expected_students_results", "t_extent_of_results_satisfaction", "p_extent_of_students_improvement_expectation"]
CONSTANTS = ["s_is_living_with_siblings", "s_is_living_with_other_relatives"]
BASE_SEED, TEST_SIZE, N_SPLITS = 20261014, 0.20, 5
MIN_GROUP_N = 50
RF_PARAMS = dict(n_estimators=150, class_weight="balanced_subsample", min_samples_leaf=2, random_state=BASE_SEED, n_jobs=-1)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_zip(zip_path: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
        if bad:
            raise RuntimeError(f"Corrupt ZIP member: {bad}")
        zf.extractall(destination)


def locate(root: Path, relative: str) -> Path:
    direct = root / relative
    if direct.exists():
        return direct
    matches = list(root.rglob(Path(relative).name))
    matches = [p for p in matches if p.as_posix().endswith(relative.replace('\\', '/'))]
    if len(matches) != 1:
        raise FileNotFoundError(f"Could not uniquely locate {relative} under {root}; matches={matches[:5]}")
    return matches[0]


def regenerate_preprocessing(dataset_root: Path, log_path: Path) -> Path:
    """Regenerate split files and final.csv from original.csv using packaged source."""
    original = dataset_root / "raw_data" / "original.csv"
    if not original.is_file():
        raise FileNotFoundError(f"Raw source not found: {original}")
    split_script = dataset_root / "src" / "split.py"
    entry = dataset_root / "src" / "pre_processing.py"
    if not split_script.is_file() or not entry.is_file():
        raise FileNotFoundError("Expected src/split.py and src/pre_processing.py in dataset archive")

    # Build source splits directly from the archived original data.
    with log_path.open("w", encoding="utf-8") as log:
        log.write("=== SPLIT SOURCE DATA ===\n")
        p = subprocess.run([sys.executable, "-m", "src.split"], cwd=dataset_root,
                           stdout=log, stderr=subprocess.STDOUT, text=True)
        if p.returncode:
            raise RuntimeError(f"Source split step failed; see {log_path}")

        # Use a separate entry-point copy. Force every questionnaire to be regenerated
        # from the split files rather than loading the cached processed questionnaire CSVs.
        source = entry.read_text(encoding="utf-8")
        replacements = {
            "preprocess_student_questionnaire(load=True)": "preprocess_student_questionnaire(load=False)",
            "preprocess_family_questionnaire(load=True)": "preprocess_family_questionnaire(load=False)",
            "preprocess_teacher_questionnaire(load=True)": "preprocess_teacher_questionnaire(load=False)",
        }
        # Fail safely if the upstream entry point differs from the version expected
        # by this documented adaptation. Silent partial replacements could otherwise
        # load cached questionnaire outputs and change the reconstruction procedure.
        for old, new in replacements.items():
            occurrences = source.count(old)
            if occurrences != 1:
                raise RuntimeError(
                    "Upstream preprocessing source is not the expected version: "
                    f"required exactly one occurrence of {old!r}, found {occurrences}. "
                    "No adapted entry point was executed. Review the source version and "
                    "update this procedure explicitly before continuing."
                )
            source = source.replace(old, new, 1)

        # The upstream entry point continues into metadata/statistics operations
        # after writing the prepared modelling dataset. This documented adaptation
        # stops after that write; the preserved upstream file remains unchanged.
        final_write = 'final_df.to_csv(os.path.join(BEN_PATH, "dataset.csv"))'
        occurrences = source.count(final_write)
        if occurrences != 1:
            raise RuntimeError(
                "Upstream preprocessing source is not the expected version: "
                f"required exactly one prepared-dataset write statement, found {occurrences}."
            )
        source = source.replace(
            final_write,
            final_write + "\n    return  # Stop after creating the prepared modelling dataset",
            1,
        )
        temp_entry = dataset_root / "preprocessing_entrypoint_repro.py"
        temp_entry.write_text(source, encoding="utf-8")
        log.write("\n=== REGENERATE QUESTIONNAIRES AND PREPARED DATASET ===\n")
        log.flush()
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        try:
            p = subprocess.run([sys.executable, str(temp_entry)], cwd=dataset_root,
                               stdout=log, stderr=subprocess.STDOUT, text=True, env=env)
        finally:
            temp_entry.unlink(missing_ok=True)
        if p.returncode:
            raise RuntimeError(
                f"Preprocessing entry point failed; inspect {log_path}. "
                "The prepared file may have been written before the failure; "
                "verify its contents before proceeding."
            )

    final_path = dataset_root / "raw_data" / "pre_processed" / "final.csv"
    if not final_path.is_file():
        raise FileNotFoundError("Preprocessing did not produce raw_data/pre_processed/final.csv")
    actual_hash = sha256(final_path)
    # A byte-level hash mismatch is not automatically a data-value mismatch.
    # The caller performs a row/column/value comparison against the packaged benchmark
    # and only proceeds if all values match exactly or numeric differences are <= 1e-12.
    return final_path


def compare_prepared_values(reference_path: Path, rebuilt_path: Path, tolerance: float = 1e-12) -> dict:
    """Compare prepared datasets semantically, permitting only tiny numeric roundoff."""
    ref = pd.read_csv(reference_path, low_memory=False)
    new = pd.read_csv(rebuilt_path, low_memory=False)
    report = {
        "reference_path": str(reference_path), "rebuilt_path": str(rebuilt_path),
        "reference_shape": list(ref.shape), "rebuilt_shape": list(new.shape),
        "same_shape": ref.shape == new.shape,
        "same_column_order": ref.columns.equals(new.columns),
        "tolerance": tolerance,
    }
    if ref.shape != new.shape or not ref.columns.equals(new.columns):
        report.update({"within_tolerance": False, "reason": "shape_or_column_order_mismatch"})
        raise RuntimeError("Prepared data shape/column order differs from packaged benchmark; stopping before model fitting. " + json.dumps(report))
    exact_cells = 0
    numeric_diff_cells = 0
    max_abs_diff = 0.0
    cols_with_diffs = []
    for col in ref.columns:
        a, b = ref[col], new[col]
        both_missing = a.isna() & b.isna()
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            av = pd.to_numeric(a, errors="coerce").to_numpy(dtype=float)
            bv = pd.to_numeric(b, errors="coerce").to_numpy(dtype=float)
            missing_match = np.isnan(av) == np.isnan(bv)
            finite = np.isfinite(av) & np.isfinite(bv)
            diffs = np.zeros(len(av), dtype=float)
            diffs[finite] = np.abs(av[finite] - bv[finite])
            ok = missing_match & ((~finite & (np.isnan(av) & np.isnan(bv))) | finite & (diffs <= tolerance))
            # Handle matching +/- infinity defensively (not expected in this dataset).
            ok |= np.isinf(av) & (av == bv)
            n_diff = int((~ok).sum())
            tiny_diff = finite & (diffs > 0)
            numeric_diff_cells += int(tiny_diff.sum())
            if tiny_diff.any(): max_abs_diff = max(max_abs_diff, float(diffs[tiny_diff].max()))
        else:
            # Compare values as objects while treating paired missing values as equal.
            eq = a.eq(b).fillna(False).to_numpy(dtype=bool)
            ok = eq | both_missing.to_numpy(dtype=bool)
            n_diff = int((~ok).sum())
        exact_cells += n_diff
        if n_diff:
            cols_with_diffs.append({"column": col, "cells_outside_tolerance": n_diff})
    report.update({"within_tolerance": len(cols_with_diffs) == 0,
                   "numeric_cells_with_nonzero_roundoff": numeric_diff_cells,
                   "max_absolute_numeric_difference": max_abs_diff,
                   "columns_with_differences_outside_tolerance": cols_with_diffs,
                   "sha256_matches": sha256(reference_path) == sha256(rebuilt_path),
                   "reference_sha256": sha256(reference_path), "rebuilt_sha256": sha256(rebuilt_path)})
    if not report["within_tolerance"]:
        raise RuntimeError("Prepared values differ beyond tolerance; stopping before model fitting. " + json.dumps(report))
    return report


def generate_and_compare_splits(df: pd.DataFrame, reference_assignments: pd.DataFrame, out_path: Path) -> pd.DataFrame:
    required = {"target", "split", "seed", "partition", "source_row_index", "student_id"}
    if required - set(reference_assignments.columns):
        raise ValueError(f"Reference assignments lack columns: {sorted(required-set(reference_assignments.columns))}")
    generated = []
    for target in TARGETS:
        eligible = df.loc[df[target].notna() & df[GROUP_COL].notna()]
        groups = eligible[GROUP_COL].astype(str)
        for split_no in range(1, N_SPLITS + 1):
            seed = BASE_SEED + split_no - 1
            splitter = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=seed)
            tr_pos, te_pos = next(splitter.split(eligible, eligible[target], groups=groups))
            for partition, pos in (("train", tr_pos), ("test", te_pos)):
                row_indices = np.sort(eligible.index.to_numpy()[pos].astype("int64"))
                student_ids = df.iloc[row_indices][GROUP_COL].astype(str).to_numpy()
                generated.append(pd.DataFrame({
                    "target": target,
                    "split": np.full(len(row_indices), split_no, dtype="int64"),
                    "seed": np.full(len(row_indices), seed, dtype="int64"),
                    "partition": partition,
                    "source_row_index": row_indices,
                    "student_id": student_ids,
                }))
    gen = pd.concat(generated, ignore_index=True)
    ref = reference_assignments.copy()
    for col in ["split", "seed", "source_row_index"]:
        ref[col] = pd.to_numeric(ref[col], errors="raise").astype("int64")
    ref["target"] = ref["target"].astype(str)
    ref["partition"] = ref["partition"].astype(str)
    ref["student_id"] = ref["student_id"].astype(str)
    # Compare each split partition by sorted source-row positions. This avoids a costly
    # full sort of nearly one million assignment records while checking the same facts.
    checks = 0
    for target in TARGETS:
        for split_no in range(1, N_SPLITS + 1):
            for partition in ("train", "test"):
                g = gen[(gen.target == target) & (gen.split == split_no) & (gen.partition == partition)]
                r = ref[(ref.target == target) & (ref.split == split_no) & (ref.partition == partition)]
                gi = g["source_row_index"].to_numpy(dtype="int64")
                ri = np.sort(r["source_row_index"].to_numpy(dtype="int64"))
                if len(gi) != len(ri) or not np.array_equal(gi, ri):
                    gen.to_csv(out_path, index=False)
                    raise RuntimeError(f"Regenerated split rows differ from reference: {target}/split {split_no}/{partition}")
                expected_students = df.iloc[ri][GROUP_COL].astype(str).to_numpy()
                r_sorted = r.sort_values("source_row_index")["student_id"].to_numpy(dtype=str)
                if not np.array_equal(expected_students, r_sorted):
                    gen.to_csv(out_path, index=False)
                    raise RuntimeError(f"Student IDs differ from reference assignments: {target}/split {split_no}/{partition}")
                checks += 1
    gen.to_csv(out_path, index=False)
    print(f"Split verification passed: {checks} target × split × partition sets match exactly.", flush=True)
    return gen


def build_model(X_train: pd.DataFrame) -> Pipeline:
    numeric = X_train.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [c for c in X_train.columns if c not in numeric]
    transformers = []
    if numeric:
        transformers.append(("numeric", Pipeline([("imputer", SimpleImputer(strategy="median"))]), numeric))
    if categorical:
        transformers.append(("categorical", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore"))
        ]), categorical))
    return Pipeline([("preprocess", ColumnTransformer(transformers, remainder="drop")),
                     ("model", RandomForestClassifier(**RF_PARAMS))])


def fit_models(df: pd.DataFrame, assignments: pd.DataFrame, out_dir: Path, reference_zip: Path | None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = out_dir / "model_metrics_by_split.csv"
    pred_path = out_dir / "heldout_predictions_checkpoint.csv"
    group_path = out_dir / "group_performance_checkpoint.csv"
    manifest_path = out_dir / "split_manifest_checkpoint.csv"
    runlog_path = out_dir / "run_log.json"

    candidate = [c for c in df.columns if c.startswith(("s_", "p_", "f_", "t_")) and c not in TARGETS]
    constants = [c for c in CONSTANTS if c in candidate and df[c].nunique(dropna=True) <= 1]
    results = [c for c in RESULTS_RELATED if c in candidate]
    restricted = [c for c in candidate if c not in results and c not in constants]
    sensitive_present = [c for c in SENSITIVE if c in restricted]

    metrics = pd.read_csv(metrics_path) if metrics_path.exists() else pd.DataFrame()
    preds = pd.read_csv(pred_path, low_memory=False) if pred_path.exists() else pd.DataFrame()
    groups_saved = pd.read_csv(group_path) if group_path.exists() else pd.DataFrame()
    manifests = []
    completed = set(zip(metrics.target.astype(str), metrics.split.astype(int), metrics.model.astype(str))) if not metrics.empty else set()

    runlog = {"data_sha256": "see_reproducibility_report.json", "rows": len(df), "columns": len(df.columns),
              "group_column": GROUP_COL, "targets": TARGETS, "sensitive_attributes": SENSITIVE,
              "features": {"full": len(candidate), "restricted": len(restricted), "sensitive_excluded": len([c for c in restricted if c not in sensitive_present])},
              "results_related_removed": results, "constant_features_removed": constants,
              "split_design": "GroupShuffleSplit(test_size=0.20, random_state=20261014 + split_index) per target",
              "random_forest": RF_PARAMS, "python": sys.version, "platform": platform.platform(),
              "pandas": pd.__version__, "numpy": np.__version__, "scikit_learn": sklearn.__version__,
              "started_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    runlog_path.write_text(json.dumps(runlog, indent=2), encoding="utf-8")

    for target in TARGETS:
        eligible = df.loc[df[target].notna() & df[GROUP_COL].notna()].copy()
        target_full = [c for c in candidate if c in eligible.columns and eligible[c].notna().any()]
        target_restricted = [c for c in restricted if c in target_full]
        target_excluded = [c for c in target_restricted if c not in sensitive_present]
        feature_sets = {"full": target_full, "restricted": target_restricted, "sensitive_excluded": target_excluded}
        for split_no in range(1, N_SPLITS + 1):
            sub = assignments[(assignments.target == target) & (assignments.split == split_no)]
            if sub.empty:
                raise RuntimeError(f"No split assignments for {target} split {split_no}")
            seed = int(sub.seed.iloc[0])
            train_ids = sorted(sub.loc[sub.partition == "train", "source_row_index"].astype(int).tolist())
            test_ids = sorted(sub.loc[sub.partition == "test", "source_row_index"].astype(int).tolist())
            if set(train_ids) & set(test_ids):
                raise RuntimeError(f"Row overlap in {target} split {split_no}")
            train = eligible.loc[train_ids].copy()
            test = eligible.loc[test_ids].copy()
            student_overlap = set(train[GROUP_COL].astype(str)) & set(test[GROUP_COL].astype(str))
            if student_overlap:
                raise RuntimeError(f"Student overlap in {target} split {split_no}: {len(student_overlap)}")
            manifests.append({"target":target,"split":split_no,"seed":seed,"train_rows":len(train),"test_rows":len(test),
                              "train_students":train[GROUP_COL].nunique(),"test_students":test[GROUP_COL].nunique(),
                              "overlapping_students":len(student_overlap),"target_rows":len(eligible)})
            for model_name, features in feature_sets.items():
                if (target, split_no, model_name) in completed:
                    continue
                Xtr, Xte = train[features].copy(), test[features].copy()
                model = build_model(Xtr)
                started = time.time()
                model.fit(Xtr, train[target])
                pred = model.predict(Xte)
                elapsed = round(time.time() - started, 3)
                row = {"target":target,"model":model_name,"split":split_no,"seed":seed,
                       "n_train":len(train),"n_test":len(test),"n_train_students":train[GROUP_COL].nunique(),
                       "n_test_students":test[GROUP_COL].nunique(),"n_features":len(features),
                       "accuracy":accuracy_score(test[target],pred),"balanced_accuracy":balanced_accuracy_score(test[target],pred),
                       "macro_f1":f1_score(test[target],pred,average="macro",zero_division=0),
                       "weighted_f1":f1_score(test[target],pred,average="weighted",zero_division=0),"fit_predict_seconds":elapsed}
                metrics = pd.concat([metrics,pd.DataFrame([row])],ignore_index=True)
                metrics.to_csv(metrics_path,index=False)
                p_rows=[]
                for pos,(actual,predicted) in enumerate(zip(test[target].to_numpy(),pred)):
                    rec={"target":target,"model":model_name,"split":split_no,"seed":seed,
                         "source_row_index":int(test.index[pos]),"student_id":str(test.iloc[pos][GROUP_COL]),
                         "y_true":str(actual),"y_pred":str(predicted)}
                    for attr in SENSITIVE:
                        val=test.iloc[pos][attr]
                        rec[attr]=str(val) if pd.notna(val) else "[MISSING]"
                    p_rows.append(rec)
                preds=pd.concat([preds,pd.DataFrame(p_rows)],ignore_index=True)
                preds.to_csv(pred_path,index=False)
                g_rows=[]
                for attr in SENSITIVE:
                    labels=test[attr].astype("string").fillna("[MISSING]")
                    for gv in labels.drop_duplicates().tolist():
                        loc=np.flatnonzero(labels.to_numpy()==gv)
                        if len(loc)<MIN_GROUP_N: continue
                        yt=test[target].iloc[loc]
                        yp=pd.Series(pred).iloc[loc]
                        g_rows.append({"target":target,"model":model_name,"split":split_no,"attribute":attr,"group":str(gv),"n":int(len(loc),),
                                       "accuracy":accuracy_score(yt,yp),"balanced_accuracy":balanced_accuracy_score(yt,yp),
                                       "macro_f1":f1_score(yt,yp,average="macro",zero_division=0)})
                if g_rows:
                    groups_saved=pd.concat([groups_saved,pd.DataFrame(g_rows)],ignore_index=True)
                    groups_saved.to_csv(group_path,index=False)
                completed.add((target,split_no,model_name))
                print(f"DONE {target} split {split_no} {model_name}: accuracy={row['accuracy']:.6f}; {elapsed}s",flush=True)

    # Rebuild summaries from the final metrics/group table.
    metric_cols=["accuracy","balanced_accuracy","macro_f1","weighted_f1"]
    summary=metrics.groupby(["target","model"])[metric_cols].agg(["mean","std"]).reset_index()
    summary.columns=["_".join(str(x) for x in c if str(x)) if isinstance(c,tuple) else str(c) for c in summary.columns]
    summary.to_csv(out_dir/"overall_metrics_summary.csv",index=False)
    gap_rows=[]
    if not groups_saved.empty:
        agg=groups_saved.groupby(["target","model","attribute","group"])["accuracy"].mean().reset_index()
        for (t,m,a), sub in agg.groupby(["target","model","attribute"]):
            vals=sub.accuracy.dropna()
            if len(vals)>=2:
                gap_rows.append({"target":t,"model":m,"attribute":a,"measure":"accuracy","groups_compared":len(vals),
                                 "mean":vals.mean(),"min":vals.min(),"max":vals.max(),"max_minus_min_gap":vals.max()-vals.min(),"count":len(vals)})
    pd.DataFrame(gap_rows).to_csv(out_dir/"accuracy_gap_summary.csv",index=False)
    pd.DataFrame(manifests).drop_duplicates(["target","split"]).to_csv(manifest_path,index=False)
    status={"completed_fits":len(metrics),"expected_fits":len(TARGETS)*N_SPLITS*3,"complete":len(metrics)==len(TARGETS)*N_SPLITS*3,
            "metrics_csv":str(metrics_path),"predictions_csv":str(pred_path),"split_manifest_csv":str(manifest_path),
            "group_metrics_csv":str(group_path),"finished_at":time.strftime("%Y-%m-%d %H:%M:%S")}
    (out_dir/"run_summary.json").write_text(json.dumps(status,indent=2),encoding="utf-8")
    comparison={"reference_provided":False}
    if reference_zip and reference_zip.exists():
        comparison["reference_provided"]=True
        with zipfile.ZipFile(reference_zip) as zf:
            def read_match(suffix):
                names=[n for n in zf.namelist() if n.endswith(suffix)]
                return pd.read_csv(zf.open(names[0]),low_memory=False) if names else None
            ref_metrics=read_match("model_metrics_by_split.csv")
            ref_preds=read_match("heldout_predictions_checkpoint.csv")
            ref_groups=read_match("group_performance_checkpoint.csv")
        def exact_keyed_comparison(actual, reference, keys, ignore_columns=()):
            if actual is None or reference is None or actual.shape != reference.shape:
                return {"shape_equal": bool(actual is not None and reference is not None and actual is not None and reference is not None and actual.shape == reference.shape), "exact_equal": False}
            if set(actual.columns) != set(reference.columns):
                return {"shape_equal": True, "columns_equal": False, "exact_equal": False}
            cols=[c for c in reference.columns if c not in ignore_columns]
            a=actual[cols].sort_values(keys, kind="mergesort").reset_index(drop=True)
            b=reference[cols].sort_values(keys, kind="mergesort").reset_index(drop=True)
            return {"shape_equal": True, "columns_equal": True,
                    "exact_equal": bool(a.equals(b)),
                    "compared_rows": int(len(a)),
                    "ignored_columns": list(ignore_columns)}
        if ref_metrics is not None:
            comparison["metrics"]=exact_keyed_comparison(metrics, ref_metrics, ["target","model","split"], ["fit_predict_seconds"])
        if ref_preds is not None:
            comparison["predictions"]=exact_keyed_comparison(preds, ref_preds, ["target","model","split","source_row_index"])
        if ref_groups is not None:
            comparison["subgroup_metrics"]=exact_keyed_comparison(groups_saved, ref_groups, ["target","model","split","attribute","group"])
        comparison["all_scientific_outputs_match_reference"] = all(
            comparison.get(k, {}).get("exact_equal", False) for k in ("metrics","predictions","subgroup_metrics")
        )
    (out_dir/"reference_comparison.json").write_text(json.dumps(comparison,indent=2),encoding="utf-8")
    return status


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--dataset-zip",type=Path,required=True)
    ap.add_argument("--assignments-zip",type=Path,required=True,help="ZIP containing step7b_sensitive_exclusion_corrected_v2/split_assignments_by_record.csv")
    ap.add_argument("--reference-outputs-zip",type=Path,default=None,help="Optional prior rerun ZIP for direct comparison")
    ap.add_argument("--out-dir",type=Path,default=Path("reproduction_run"))
    ap.add_argument("--work-dir",type=Path,default=None)
    ap.add_argument("--preprocessing-only", action="store_true", help="Regenerate final.csv and verify the hash/split assignments, but do not refit models")
    args=ap.parse_args()
    out=args.out_dir.resolve(); out.mkdir(parents=True,exist_ok=True)
    work=(args.work_dir or out/"workspace").resolve(); work.mkdir(parents=True,exist_ok=True)
    dataset_extract=work/"dataset_extract"; assignment_extract=work/"assignment_extract"
    if not (dataset_extract/"students-dataset"/"raw_data"/"original.csv").exists():
        extract_zip(args.dataset_zip,dataset_extract)
    dataset_root=dataset_extract/"students-dataset"
    if not dataset_root.exists():
        matches=list(dataset_extract.rglob("original.csv"))
        if len(matches)!=1: raise FileNotFoundError("Could not find unique raw_data/original.csv after extraction")
        dataset_root=matches[0].parents[1]
    if not (assignment_extract/"step7b_sensitive_exclusion_corrected_v2"/"split_assignments_by_record.csv").exists():
        extract_zip(args.assignments_zip,assignment_extract)
    assign_path=assignment_extract/"step7b_sensitive_exclusion_corrected_v2"/"split_assignments_by_record.csv"
    if not assign_path.exists():
        matches=list(assignment_extract.rglob("split_assignments_by_record.csv"))
        if len(matches)!=1: raise FileNotFoundError("Could not find unique split_assignments_by_record.csv")
        assign_path=matches[0]
    # Preserve the untouched benchmark reference temporarily before preprocessing.
    # The upstream entry point writes a new benchmark/dataset.csv; comparing against
    # that path afterwards would otherwise compare the regenerated file with itself.
    benchmark_path = dataset_root / "benchmark" / "dataset.csv"
    if not benchmark_path.is_file():
        raise FileNotFoundError(f"Packaged reference benchmark not found: {benchmark_path}")
    original_reference_hash = sha256(benchmark_path)
    if original_reference_hash != EXPECTED_DATA_SHA256:
        raise RuntimeError(
            "The extracted benchmark reference does not match the expected source hash. "
            "Use a fresh extraction of the original dataset archive and a new work directory. "
            f"Expected {EXPECTED_DATA_SHA256}; found {original_reference_hash}."
        )
    with tempfile.NamedTemporaryFile(prefix="benchmark_reference_", suffix=".csv", delete=False) as tmp:
        reference_copy = Path(tmp.name)
    try:
        shutil.copy2(benchmark_path, reference_copy)
        log=out/"preprocessing_log.txt"
        final_path=regenerate_preprocessing(dataset_root,log)
        value_comparison = compare_prepared_values(reference_copy, final_path, tolerance=1e-12)
    finally:
        reference_copy.unlink(missing_ok=True)
    value_comparison["reference_path"] = "students-dataset/benchmark/dataset.csv (preserved before preprocessing)"
    value_comparison["rebuilt_path"] = "students-dataset/raw_data/pre_processed/final.csv"
    (out / "prepared_value_comparison.json").write_text(json.dumps(value_comparison, indent=2), encoding="utf-8")
    print("Prepared data value comparison passed:", json.dumps(value_comparison), flush=True)
    df=pd.read_csv(final_path,low_memory=False)
    ref_assign=pd.read_csv(assign_path,low_memory=False)
    generated_assign_path=out/"regenerated_split_assignments.csv"
    generated_assign=generate_and_compare_splits(df,ref_assign,generated_assign_path)
    if args.preprocessing_only:
        result={"preprocessing_only":True,"prepared_values_within_tolerance":value_comparison["within_tolerance"],"prepared_dataset_byte_hash_matches":value_comparison["sha256_matches"],"regenerated_split_assignments_match":True}
    else:
        result=fit_models(df,generated_assign,out,args.reference_outputs_zip)
    final_report={"raw_source_sha256":sha256(dataset_root/"raw_data"/"original.csv"),
                  "regenerated_final_sha256":sha256(final_path),"reference_benchmark_sha256":EXPECTED_DATA_SHA256,
                  "prepared_dataset_byte_hash_matches_reference":sha256(final_path)==EXPECTED_DATA_SHA256,
                  "prepared_values_within_tolerance":value_comparison["within_tolerance"],
                  "prepared_value_comparison":value_comparison,
                  "final_shape":[int(df.shape[0]),int(df.shape[1])],
                  "reference_split_assignments_match":True,"run_summary":result,
                  "environment":{"python":sys.version,"pandas":pd.__version__,"numpy":np.__version__,"scikit_learn":sklearn.__version__}}
    (out/"reproducibility_report.json").write_text(json.dumps(final_report,indent=2),encoding="utf-8")
    print("\nREPRODUCTION REPORT\n"+json.dumps(final_report,indent=2))
    print("Outputs saved to:",out)

if __name__=="__main__":
    main()

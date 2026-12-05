

# Interpretation of the Preserved Original Random Forest Metrics

The file `performance_metrics_500_tree.json` preserves the performance values recorded by the original benchmark implementation for the `original` and `final` dataset representations using a 500-tree Random Forest classifier.

Inspection of the corresponding preserved implementation (`bias_preservation_original.py`) establishes that this evaluation was conducted without cross-validation or a held-out test set. For each dataset representation and target, the classifier was fitted on the available feature matrix and then used to predict on that same matrix. Accuracy, weighted precision and weighted recall were calculated from those in-sample predictions.

These values are therefore **training-set resubstitution metrics**. They must not be interpreted as estimates of performance on unseen students, independent test-set performance, or evidence of generalisation. The presence of a `StratifiedKFold` import in the source file does not change this interpretation: the reported metric-generation section is explicitly labelled "No cross-validation" and does not use that splitter.

The labels `original` and `final` identify the two dataset representations evaluated by the original implementation. They do not identify training and testing partitions.

The original JSON and source implementation are retained unchanged for provenance. These historical in-sample metrics are distinct from the student-grouped model reconstruction documented in the main release. The latter uses student-level grouping and is the relevant analysis for assessing performance on held-out students.

No attempt has been made to recalculate, replace, or reinterpret the original numerical values as independent predictive-performance estimates.

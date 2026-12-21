from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "delivery_ml_dataset.csv"
)

REPORT_PATH = (
    PROJECT_ROOT / "reports" / "generated"
    / "random_forest_temporal_no_year_metrics.json"
)

MODEL_PATH = (
    PROJECT_ROOT / "models" / "artifacts"
    / "random_forest_temporal_no_year.joblib"
)

THRESHOLD_PATH = (
    PROJECT_ROOT / "models" / "artifacts"
    / "random_forest_temporal_no_year_threshold.json"
)

RANDOM_STATE = 42
N_SPLITS = 5
TARGET = "late_delivery_flag"


def build_model(numerical_features, categorical_features):

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numerical", numerical_pipeline, numerical_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    classifier = RandomForestClassifier(
        n_estimators=400,
        max_features="sqrt",
        max_depth=None,
        min_samples_leaf=2,
        class_weight="balanced_subsample",
        random_state=RANDOM_STATE,
        n_jobs=-1
    )

    return Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])


def main():

    print("=" * 65)
    print("RANDOM FOREST CHRONOLOGICAL EVALUATION - NO YEAR")
    print("=" * 65)

    df = pd.read_csv(DATASET_PATH)

    train = df[df["approval_year"] <= 2017].copy()
    test = df[df["approval_year"] == 2018].copy()

    if train.empty or test.empty:
        raise ValueError("Training or testing partition is empty.")

    X_train = train.drop(columns=[TARGET, "approval_year"])
    y_train = train[TARGET].astype(int)

    X_test = test.drop(columns=[TARGET, "approval_year"])
    y_test = test[TARGET].astype(int)

    numerical_features = X_train.select_dtypes(
        include=["int64", "float64"]
    ).columns.tolist()

    categorical_features = X_train.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    print(f"\nTraining records: {len(train):,}")
    print(f"Testing records: {len(test):,}")
    print(f"Training late rate: {y_train.mean():.2%}")
    print(f"Testing late rate: {y_test.mean():.2%}")

    # Group identical predictor rows within the training period.
    groups = pd.util.hash_pandas_object(
        X_train,
        index=False
    ).to_numpy()

    splitter = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    oof_probabilities = np.full(len(X_train), np.nan)

    print("\nGenerating training OOF predictions...")

    for fold, (fit_idx, validation_idx) in enumerate(
        splitter.split(X_train, y_train, groups=groups),
        start=1
    ):

        fold_model = build_model(
            numerical_features,
            categorical_features
        )

        fold_model.fit(
            X_train.iloc[fit_idx],
            y_train.iloc[fit_idx]
        )

        oof_probabilities[validation_idx] = (
            fold_model.predict_proba(
                X_train.iloc[validation_idx]
            )[:, 1]
        )

        print(f"Completed fold {fold}/{N_SPLITS}")

    if np.isnan(oof_probabilities).any():
        raise ValueError("Missing OOF predictions.")

    # Select threshold using training OOF predictions only.
    threshold_results = []

    for threshold in np.arange(0.01, 0.501, 0.005):

        predictions = (
            oof_probabilities >= threshold
        ).astype(int)

        threshold_results.append({
            "threshold": float(threshold),
            "precision": float(
                precision_score(
                    y_train, predictions, zero_division=0
                )
            ),
            "recall": float(
                recall_score(
                    y_train, predictions, zero_division=0
                )
            ),
            "f1_score": float(
                f1_score(
                    y_train, predictions, zero_division=0
                )
            )
        })

    threshold_df = pd.DataFrame(threshold_results)

    best = threshold_df.sort_values(
        by=["f1_score", "precision", "threshold"],
        ascending=[False, False, False]
    ).iloc[0]

    optimal_threshold = float(best["threshold"])

    print(f"\nSelected OOF threshold: {optimal_threshold:.3f}")
    print(f"OOF precision: {best['precision']:.4f}")
    print(f"OOF recall: {best['recall']:.4f}")
    print(f"OOF F1: {best['f1_score']:.4f}")

    # Fit final temporal model using all earlier-period records.
    print("\nTraining final temporal model...")

    model = build_model(
        numerical_features,
        categorical_features
    )

    model.fit(X_train, y_train)

    # Evaluate once on the later 2018 test set.
    test_probabilities = model.predict_proba(X_test)[:, 1]

    default_predictions = (
        test_probabilities >= 0.50
    ).astype(int)

    tuned_predictions = (
        test_probabilities >= optimal_threshold
    ).astype(int)

    def evaluate(y_true, predictions, probabilities):

        return {
            "accuracy": float(
                accuracy_score(y_true, predictions)
            ),
            "precision": float(
                precision_score(
                    y_true, predictions, zero_division=0
                )
            ),
            "recall": float(
                recall_score(
                    y_true, predictions, zero_division=0
                )
            ),
            "f1_score": float(
                f1_score(
                    y_true, predictions, zero_division=0
                )
            ),
            "roc_auc": float(
                roc_auc_score(y_true, probabilities)
            ),
            "pr_auc": float(
                average_precision_score(y_true, probabilities)
            ),
            "classification_report": classification_report(
                y_true,
                predictions,
                output_dict=True,
                zero_division=0
            ),
            "confusion_matrix": confusion_matrix(
                y_true,
                predictions,
                labels=[0, 1]
            ).tolist()
        }

    results = {
        "model": "Random Forest - Chronological Evaluation",
        "training_period": "2016-2017",
        "testing_period": "2018",
        "training_records": len(train),
        "testing_records": len(test),
        "training_late_rate": float(y_train.mean()),
        "testing_late_rate": float(y_test.mean()),
        "threshold_selection_method": (
            "Maximum F1-score from 5-fold training OOF predictions"
        ),
        "selected_threshold": optimal_threshold,
        "oof_precision": float(best["precision"]),
        "oof_recall": float(best["recall"]),
        "oof_f1_score": float(best["f1_score"]),
        "test_default_threshold_0_50": evaluate(
            y_test,
            default_predictions,
            test_probabilities
        ),
        "test_optimized_threshold": evaluate(
            y_test,
            tuned_predictions,
            test_probabilities
        )
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    with open(THRESHOLD_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "model": "Random Forest - Chronological Evaluation",
            "optimal_threshold": optimal_threshold,
            "selection_method": "Maximum OOF F1-score",
            "cross_validation_folds": N_SPLITS,
            "random_state": RANDOM_STATE
        }, f, indent=4)

    joblib.dump(model, MODEL_PATH)

    print("\n========== 2018 TEST RESULTS ==========")

    for label, result in [
        ("DEFAULT THRESHOLD 0.50",
         results["test_default_threshold_0_50"]),
        ("OPTIMISED THRESHOLD",
         results["test_optimized_threshold"])
    ]:

        print(f"\n{label}")

        for metric in [
            "accuracy", "precision", "recall",
            "f1_score", "roc_auc", "pr_auc"
        ]:
            print(f"{metric}: {result[metric]:.4f}")

        print("Confusion matrix:")
        print(np.array(result["confusion_matrix"]))

    print("\nSaved temporal evaluation:")
    print(REPORT_PATH)
    print(THRESHOLD_PATH)
    print(MODEL_PATH)


if __name__ == "__main__":
    main()

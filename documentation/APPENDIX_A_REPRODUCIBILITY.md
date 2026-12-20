# Appendix A – Reproducibility and Technical Transparency

## A.1 Development Environment

The E-Commerce Business Intelligence and Decision Support System was developed using Visual Studio Code as the primary integrated development environment (IDE), with Ubuntu running through Windows Subsystem for Linux (WSL 2).

### A.1.1 Hardware Specifications

| Component | Specification |
|---|---|
| Processor | Intel Core i5-8250U @ 1.60 GHz |
| Logical CPUs | 8 |
| Architecture | x86_64 |
| Memory available to WSL at inspection | 7.7 GiB |
| Operating System | Ubuntu 24.04.5 LTS |
| Execution Environment | Windows Subsystem for Linux 2 |

The reported memory represents the memory available to the WSL environment at the time of inspection.

### A.1.2 Software Environment

| Component | Version / Configuration |
|---|---|
| IDE | Visual Studio Code |
| Python | 3.12.3 |
| Virtual Environment | Python venv |
| Database | DuckDB 1.5.6 |
| Version Control | Git |
| Repository Hosting | GitHub |
| Operating System Environment | Ubuntu 24.04.5 LTS (WSL 2) |

### A.1.3 Python Dependencies

The project uses the following principal Python libraries:

| Library | Installed Version | Purpose |
|---|---:|---|
| Pandas | 2.3.3 | Data manipulation |
| NumPy | 2.5.4 | Numerical operations |
| DuckDB | 1.5.6 | Analytical database |
| Scikit-learn | 1.9.1 | Machine learning |
| Streamlit | 1.67.0 | Interactive application |
| Plotly | 6.9.0 | Interactive visualisation |
| Matplotlib | 3.11.2 | Visualisation |
| Seaborn | 0.13.2 | Statistical visualisation |
| Joblib | 1.6.0 | Model persistence |
| PyYAML | 6.0.3 | Configuration handling |
| Pytest | 9.2.0 | Testing framework |
| SciPy | 1.18.1 | Scientific computing |

The complete installed environment is recorded in `requirements-lock.txt`. The principal dependency constraints are maintained in `requirements.txt`.

---

## A.2 Dataset Availability and Data Sources

### A.2.1 Dataset Source

The project uses the Brazilian E-Commerce Public Dataset by Olist.

The dataset contains historical e-commerce transactions and associated information relating to customers, orders, products, sellers, payments, reviews, and geographical locations.

The nine original CSV datasets are included in the project's GitHub repository under `data/raw/`.

### A.2.2 Source Dataset Inventory

| Dataset | Database Table | Records |
|---|---|---:|
| Orders | orders | 99,441 |
| Order Items | order_items | 112,650 |
| Order Payments | order_payments | 103,886 |
| Order Reviews | order_reviews | 99,224 |
| Customers | customers | 99,441 |
| Sellers | sellers | 3,095 |
| Products | products | 32,951 |
| Geolocation | geolocation | 1,000,163 |
| Product Category Translation | category_translation | 71 |
| **Total** | **9 tables** | **1,550,922** |

The source CSV files are retained separately from the processed machine-learning dataset.

### A.2.3 Data Availability

The repository contains:

- Nine original CSV datasets.
- DuckDB analytical database.
- SQL view definitions.
- Processed machine-learning dataset.
- Trained Logistic Regression and Random Forest model artifacts.
- Model evaluation reports.
- Data validation and profiling reports.

The central database is stored at:

`database/ecommerce.duckdb`

---

## A.3 Data Engineering and Preprocessing

### A.3.1 Data Ingestion

The nine original CSV files are loaded into DuckDB using:

`src/ingestion/load_to_duckdb.py`

The ingestion process:

1. Checks the availability of the required CSV files.
2. Reads the source datasets using DuckDB CSV ingestion.
3. Creates the corresponding database tables.
4. Records the row and column counts.
5. Generates an ingestion report.

The ingestion process uses `CREATE OR REPLACE TABLE`. Therefore, executing it against an existing database replaces the corresponding source tables. A database backup is recommended before rebuilding.

### A.3.2 Raw Data Validation

The raw data validation process checks:

- Source file existence.
- Non-empty datasets.
- CSV header availability.
- Required columns.
- Unexpected columns.
- Record availability.

The validation implementation is located at:

`src/ingestion/validate_raw_data.py`

### A.3.3 Data Quality and Relationship Validation

Data quality assessment and relationship validation are performed using:

- `src/data/data_quality_assessment.py`
- `src/data/validate_relationships.py`
- `src/data/profile_dataset.py`

The process assesses missing values, duplicate records, delivery date anomalies, primary-key uniqueness, and foreign-key relationships.

Repeated review identifiers are retained and treated as a data-grain consideration rather than automatically removed.

### A.3.4 Analytical SQL Views

The project contains 21 SQL analytical views under:

`sql/views/`

The registration script is:

`src/ingestion/create_sql_views.py`

The script checks the SQL file inventory, creates the views in dependency order, verifies their existence, and tests whether they can be queried.

A transaction is used so that view creation can be rolled back if an error occurs.

### A.3.5 Machine-Learning Dataset Preparation

The processed delivery prediction dataset is generated by:

`src/data/prepare_delivery_ml_dataset.py`

The resulting dataset contains:

| Attribute | Value |
|---|---:|
| Total records | 96,456 |
| Predictors | 20 |
| Target variables | 1 |
| Late-delivery records | 6,534 |
| On-time/early records | 89,922 |
| Late-delivery proportion | 6.77% |
| On-time/early proportion | 93.23% |

The target variable is `late_delivery_flag`.

- `1`: Actual delivery date is later than the estimated delivery date.
- `0`: Actual delivery date is on or before the estimated delivery date.

The dataset includes order approval timing, estimated delivery lead time, customer and seller geographical information, order characteristics, merchandise value, freight value, and product attributes.

Actual delivery outcomes and other post-outcome information are excluded from the predictive feature set.

The prediction point is assumed to be order approval time. The operational availability of the estimated delivery date at that point requires independent business-process confirmation.

Missing numerical and categorical predictor values are handled through preprocessing pipelines during model training.

---

## A.4 Experimental Design and Data Splitting

The machine-learning experiments use a stratified group-based train/test partitioning approach.

The implementation uses:

`StratifiedGroupKFold`

The configuration is:

| Parameter | Configuration |
|---|---|
| Number of folds | 5 |
| Shuffling | Enabled |
| Random state | 42 |
| Grouping approach | Identical predictor-row hashes |
| Training records | 77,164 |
| Test records | 19,292 |

The grouping mechanism uses hashes of predictor rows to reduce the possibility of identical feature records appearing across training and test partitions.

The evaluation is not based on chronological partitioning. Therefore, the results should not be interpreted as a full simulation of future-period deployment performance.

---

## A.5 Machine-Learning Model Configurations

### A.5.1 Baseline Model – Logistic Regression

The baseline model uses Scikit-learn Logistic Regression.

| Parameter | Configuration |
|---|---|
| Algorithm | Logistic Regression |
| Class weighting | balanced |
| Maximum iterations | 2,000 |
| Random state | 42 |
| Numerical preprocessing | Median imputation and standardisation |
| Categorical preprocessing | Most-frequent imputation and one-hot encoding |

The preprocessing and classification steps are implemented within a Scikit-learn pipeline.

### A.5.2 Improved Model – Random Forest

The improved model uses a Random Forest classifier.

| Parameter | Configuration |
|---|---|
| Algorithm | Random Forest |
| Number of estimators | 400 |
| Maximum features | sqrt |
| Minimum samples per leaf | 2 |
| Maximum depth | None |
| Class weighting | balanced_subsample |
| Random state | 42 |
| Parallel processing | n_jobs = -1 |
| Numerical preprocessing | Median imputation |
| Categorical preprocessing | Most-frequent imputation and one-hot encoding |

The model uses a preprocessing pipeline to handle missing values and categorical variables.

### A.5.3 Random Seeds

The principal random seed used in the experimental scripts is:

`RANDOM_STATE = 42`

It is applied to the train/test partitioning, cross-validation configuration, and model-related stochastic operations where supported.

---

## A.6 Classification Threshold Optimisation

The classification threshold is optimised separately for the Logistic Regression and Random Forest models.

The threshold selection process uses out-of-fold predictions generated from the training partition.

| Parameter | Configuration |
|---|---|
| Threshold search range | 0.01–0.50 |
| Search interval | 0.005 |
| Cross-validation folds | 5 |
| Selection objective | Maximum F1-score |
| Tie-breaking | Precision, followed by higher threshold |
| Test-set usage | Final evaluation only |

The selected Random Forest threshold is approximately 0.33.

The selected Logistic Regression threshold is approximately 0.50.

The test dataset is not used to select the optimal classification threshold.

The selected threshold reflects a trade-off between identifying additional late deliveries and increasing false-positive alerts.

---

## A.7 Model Evaluation and Results

The model evaluation uses:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- ROC-AUC.
- Precision-Recall AUC.

### A.7.1 Comparative Test Results

| Metric | Logistic Regression (0.50) | Random Forest (0.33) |
|---|---:|---:|
| Accuracy | 66.37% | 89.24% |
| Precision | 12.42% | 29.75% |
| Recall | 65.49% | 43.23% |
| F1-score | 20.88% | 35.25% |
| ROC-AUC | 0.7108 | 0.7992 |
| PR-AUC | 0.1588 | 0.2871 |

The Random Forest model demonstrates stronger overall F1-score, ROC-AUC, and PR-AUC performance in the evaluated test partition.

The Logistic Regression baseline achieves higher recall at its evaluated threshold, while the Random Forest model provides a more balanced precision-recall outcome at the selected threshold.

### A.7.2 Feature Importance

Permutation feature importance is used to assess the predictive contribution of the Random Forest features.

The analysis uses:

- Random state: 42.
- Five permutation repeats.
- Average precision as the scoring measure.

The leading features include approval month, customer state, estimated delivery lead time, approval year, and dominant seller state.

Feature importance represents predictive contribution within the evaluated dataset and does not establish causal relationships.

---

## A.8 Reproducibility and Execution Instructions

The following commands are intended to reproduce the project workflow from the project root directory in Ubuntu 24.04 / WSL 2.

### A.8.1 Environment Setup

Create the virtual environment:

```bash
python3 -m venv .venv
```

Install the recorded dependency versions:

```bash
.venv/bin/python -m pip install -r requirements-lock.txt
```

### A.8.2 Data Validation

```bash
.venv/bin/python -m src.ingestion.validate_raw_data
```

### A.8.3 Database Ingestion

**Warning:** Back up the existing DuckDB database before running this rebuild operation.

```bash
.venv/bin/python -m src.ingestion.load_to_duckdb
```

### A.8.4 SQL View Creation

```bash
.venv/bin/python -m src.ingestion.create_sql_views
```

### A.8.5 Data Quality and Relationship Validation

```bash
.venv/bin/python -m src.data.data_quality_assessment
```

```bash
.venv/bin/python -m src.data.validate_relationships
```

### A.8.6 Machine-Learning Dataset Preparation

```bash
.venv/bin/python -m src.data.prepare_delivery_ml_dataset
```

### A.8.7 Model Training

```bash
.venv/bin/python -m src.models.train_logistic_regression
```

```bash
.venv/bin/python -m src.models.train_random_forest
```

### A.8.8 Threshold Optimisation

```bash
.venv/bin/python -m src.models.optimize_logistic_regression_threshold
```

```bash
.venv/bin/python -m src.models.optimize_random_forest_threshold
```

### A.8.9 Feature Importance Analysis

```bash
.venv/bin/python -m src.models.analyze_random_forest_feature_importance
```

### A.8.10 Streamlit Application

```bash
.venv/bin/python -m streamlit run app.py
```

The application can then be accessed through the local address displayed by Streamlit, normally `http://localhost:8501`.

The database, model artifacts, and generated reports should be checked after execution to confirm successful reproduction.

---

## A.9 Model and System Artefacts

The project stores the principal implementation and output artefacts in the following locations:

| Artefact | Location |
|---|---|
| Raw datasets | `data/raw/` |
| Processed ML dataset | `data/processed/` |
| DuckDB database | `database/ecommerce.duckdb` |
| SQL definitions | `sql/views/` |
| Trained models | `models/artifacts/` |
| Data validation reports | `reports/generated/` |
| Model evaluation reports | `reports/generated/` |
| Figures and visualisations | `reports/figures/` |
| Streamlit application | `app.py` and `pages/` |
| Dependency constraints | `requirements.txt` |
| Exact dependency versions | `requirements-lock.txt` |

---

## A.10 Limitations and Reproducibility Considerations

The following considerations apply when reproducing or interpreting the project results:

1. The dataset contains historical completed orders. The predictive analysis does not establish performance on future or currently active orders.
2. The evaluation uses stratified group-based partitioning rather than chronological validation.
3. The late-delivery class represents approximately 6.77% of the prepared dataset, creating a class-imbalance challenge.
4. Threshold optimisation improves the selected precision-recall balance but increases false-positive alerts.
5. Some source datasets contain missing values, repeated review identifiers, and other data-quality characteristics that require careful interpretation.
6. The availability of estimated delivery information at the assumed prediction point should be verified in an operational deployment.
7. Permutation feature importance does not establish causal relationships.
8. The implementation is based on batch data ingestion and analytical processing rather than real-time event streaming.
9. Reproduction of model results may be affected by differences in hardware, operating systems, and library implementations.

The documented configuration, dataset, random seeds, preprocessing pipelines, model settings, and evaluation approach provide a technical basis for reproducing the experiments.

---

## A.11 Repository and Version Control

The source code and project artefacts are maintained in GitHub.

**Repository:**

https://github.com/Kalana1992/Perera-M.A.K.G.-268479V

**Branch:** `main`

The project uses Git for source control and version tracking.

The repository includes the raw datasets, analytical database, SQL definitions, model artefacts, application source code, and supporting reports.

This appendix provides the technical information required to understand the development environment, reproduce the main processing stages, and interpret the experimental results.# Appendix A – Reproducibility and Technical Transparency


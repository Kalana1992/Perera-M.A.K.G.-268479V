# E-Commerce Business Intelligence and Decision Support System (BI-DSS)

**CS5998 Capstone Project – Master of Data Science & Artificial Intelligence**

## 1. Project Overview

The E-Commerce Business Intelligence and Decision Support System (BI-DSS) is an end-to-end analytics solution developed using the Brazilian E-Commerce Public Dataset by Olist.

The project transforms raw e-commerce data into meaningful business insights by integrating data engineering, analytical processing, machine learning, and interactive business intelligence dashboards.

The system focuses on sales performance, delivery operations, geographic performance, late-delivery prediction, and management decision support.

### Project Objectives

- Integrate and manage multiple e-commerce datasets within a central analytical database.
- Perform data validation, profiling, quality assessment, and preprocessing.
- Develop analytical views to support descriptive and diagnostic analysis.
- Evaluate machine-learning models to identify potential late deliveries.
- Develop interactive dashboards for operational monitoring and management decision-making.
- Present actionable insights through a Streamlit application and Power BI reports.

## 2. Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Data Processing | Pandas, NumPy |
| Database | DuckDB |
| Query Language | SQL |
| Machine Learning | Scikit-learn |
| Model Persistence | Joblib |
| Interactive Application | Streamlit |
| Data Visualisation | Plotly, Matplotlib, Seaborn |
| Business Intelligence | Microsoft Power BI |
| Database Connectivity | DuckDB ODBC |
| Version Control | Git and GitHub |
| Testing Framework | Pytest |

## 3. System Architecture

The system follows a modular architecture consisting of data ingestion, database management, analytical processing, machine-learning development, and business intelligence presentation layers.

![System Architecture](reports/figures/ecommerce_bi_dss_system_architecture.png)

**Editable architecture source:** `documentation/system_architecture.mmd`

### Main Architecture Components

1. **Data Sources:** Brazilian E-Commerce Public Dataset containing nine original CSV datasets.
2. **Data Engineering:** Python-based ingestion, validation, profiling, relationship checks, and preprocessing.
3. **Database Layer:** DuckDB stores the nine source tables and 21 registered analytical views.
4. **Analytics Layer:** SQL-based analytical views support sales, delivery, seller, geographic, and customer satisfaction analysis.
5. **Machine Learning Layer:** Logistic Regression baseline and Random Forest improved model for late-delivery classification.
6. **Application Layer:** Streamlit provides interactive analytics, predictive functionality, and decision-support capabilities.
7. **Business Intelligence Layer:** Power BI connects to DuckDB through ODBC using Import mode to provide additional reporting and visualisation.

## 4. Dataset and Data Management

The project uses the Brazilian E-Commerce Public Dataset by Olist.

Nine original CSV datasets are integrated into DuckDB:

- Customers
- Orders
- Order Items
- Order Payments
- Order Reviews
- Products
- Sellers
- Geolocation
- Product Category Translation

### Data Ingestion

The Python ingestion process loads the nine CSV datasets into DuckDB and generates an ingestion report.

**Verified ingestion results:**

- Source datasets: 9
- Total records ingested: 1,550,922
- Ingestion status: All nine datasets passed
- Database: `database/ecommerce.duckdb`

### Data Validation and Quality Assessment

The data engineering process includes:

- Raw dataset validation.
- Dataset profiling and missing-value assessment.
- Duplicate record identification.
- Primary-key and foreign-key relationship validation.
- Delivery date and timestamp anomaly assessment.
- Preparation of the machine-learning dataset.

Raw source data is retained separately from processed analytical data. Identified data-quality issues are assessed and documented rather than assuming that every anomaly represents an error that should be removed.

## 5. Analytical Database and SQL Views

DuckDB acts as the central analytical database.

The database contains:

- 9 source tables.
- 21 registered analytical views.

The analytical views support the following areas:

- Executive performance indicators.
- Monthly sales performance.
- Delivery performance.
- Delivery satisfaction.
- Geographic performance.
- Seller performance.

These views provide structured datasets for the Streamlit application and Power BI reporting.

## 6. Machine Learning – Late Delivery Prediction

The predictive analytics component focuses on classifying whether an eligible e-commerce order will be delivered after its estimated delivery date.

### Target Variable

`late_delivery_flag`

- `1`: Delivered after the estimated delivery date.
- `0`: Delivered on or before the estimated delivery date.

### Prepared Dataset

- Records: 96,456
- Predictors: 20
- Target variable: 1
- Late-delivery class: 6.77%
- On-time/early-delivery class: 93.23%

The dataset includes order approval timing, estimated delivery lead time, customer and seller locations, order characteristics, merchandise value, freight value, and product attributes.

### Models Developed

**Baseline Model – Logistic Regression**

A Logistic Regression classifier was developed as the baseline model using numerical scaling, categorical encoding, and missing-value imputation.

**Improved Model – Random Forest**

A Random Forest classifier was developed as the improved model using class weighting, preprocessing pipelines, and 400 estimators.

### Model Evaluation

The models were evaluated using a stratified group-based train/test approach.

The Random Forest decision threshold was selected using out-of-fold training predictions to maximise the F1-score. The test dataset was not used for threshold selection.

**Random Forest test-set results at the selected threshold of approximately 0.33:**

| Metric | Result |
|---|---:|
| Accuracy | 89.24% |
| Precision | 29.75% |
| Recall | 43.23% |
| F1-score | 35.25% |
| ROC-AUC | 0.7992 |
| PR-AUC | 0.2871 |

The selected threshold increases late-delivery detection compared with the default 0.50 threshold, while reducing precision and overall accuracy. This reflects the trade-off between identifying more potentially late orders and generating additional false-positive alerts.

### Model Explainability

Permutation feature importance was used to examine the contribution of input features to predictive performance.

The analysis identified approval month, customer state, estimated delivery lead time, approval year, and dominant seller state among the most influential features.

Feature importance indicates predictive contribution within the evaluated dataset; it does not establish causal relationships.

## 7. Streamlit Application

The Streamlit application provides six main sections:

1. **Executive Overview:** High-level business performance indicators and monthly sales overview.
2. **Sales Analytics:** Sales trends, product category performance, and geographic revenue analysis.
3. **Delivery Analytics:** Delivery status, delivery duration, late-delivery trends, and state-level comparisons.
4. **Geographic Analytics:** Customer distribution, revenue, order volume, and state-level performance.
5. **Predictive Analytics:** Late-delivery risk prediction using the trained Random Forest model.
6. **Decision Support:** State and seller performance comparisons, delivery satisfaction insights, and management recommendations.

### Run the Application

From the project root directory, activate the Python virtual environment and run:

```bash
.venv/bin/python -m streamlit run app.py
```

The application will be accessible through the local Streamlit address displayed in the terminal.

## 8. Power BI Integration

Microsoft Power BI Desktop is connected to the DuckDB database through the DuckDB ODBC driver.

The Power BI reporting solution currently includes:

- Executive Overview.
- Delivery & Operational Performance.
- Geographic Delivery Analysis.

The database tables and views are imported into Power BI using Import storage mode.

Power BI provides a separate reporting interface alongside the Streamlit application.

## 9. Project Structure

```text
Ecommerce_BI_DSS_Capstone/
│
├── app.py
├── requirements.txt
├── requirements-lock.txt
├── README.md
│
├── config/
│   └── project.yaml
│
├── data/
│   ├── raw/
│   ├── staging/
│   └── processed/
│
├── database/
│   └── ecommerce.duckdb
│
├── documentation/
│   ├── APPENDIX_A_REPRODUCIBILITY.md
│   ├── DEVELOPMENT_PLAN.md
│   └── system_architecture.mmd
│
├── models/
│   └── artifacts/
│
├── notebooks/
│
├── pages/
│   ├── 1_Sales_Analytics.py
│   ├── 2_Delivery_Analytics.py
│   ├── 3_Geographic_Analytics.py
│   ├── 4_Predictive_Analytics.py
│   └── 5_Decision_Support.py
│
├── reports/
│   ├── figures/
│   └── generated/
│
├── sql/
│   ├── analysis/
│   ├── schema/
│   └── views/
│
├── src/
│   ├── data/
│   ├── ingestion/
│   └── models/
│
└── tests/
```

The project is organised into separate modules for data engineering, database management, analytical processing, machine learning, application development, documentation, and testing.

## 10. Installation and Setup

### Prerequisites

- Ubuntu 24.04 or a compatible Linux environment.
- Python 3.12.
- Git.
- Git LFS (required for repository files managed through Git LFS).

### Clone the Repository

```bash
git clone https://github.com/Kalana1992/Perera-M.A.K.G.-268479V.git
cd Perera-M.A.K.G.-268479V
```

### Create and Activate the Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

For installation using the documented package constraints:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For installation using the recorded package versions:

```bash
pip install -r requirements-lock.txt
```

### Dataset and Database

The repository includes the nine original Olist CSV datasets under:

`data/raw/`

The DuckDB analytical database is located at:

`database/ecommerce.duckdb`

The trained machine-learning model artefacts are stored under:

`models/artifacts/`

These files are maintained within the repository. Git LFS must be installed and configured when retrieving files managed through Git LFS.

### Run the Streamlit Application

From the project root, with the virtual environment activated:

```bash
.venv/bin/python -m streamlit run app.py
```

The application will be accessible through the local URL displayed in the terminal.

## 11. Reproducibility and Limitations

The project documents its data preparation procedures, machine-learning configurations, evaluation methodology, and execution environment to support reproducibility and technical transparency.

A detailed reproducibility checklist is provided in:

`documentation/APPENDIX_A_REPRODUCIBILITY.md`

The appendix documents:

- Python environment, dependencies, and hardware specifications.
- Dataset sources, availability, and data preparation procedures.
- Data validation and database ingestion processes.
- Training and test dataset construction.
- Machine-learning preprocessing pipelines and model configurations.
- Random seeds, model hyperparameters, and decision-threshold selection.
- Evaluation results and generated model artefacts.
- Instructions for reproducing the main development and modelling steps.

### Limitations and Considerations

- The predictive dataset contains eligible orders with the required delivery and timestamp information.
- The late-delivery target is defined using actual and estimated delivery dates.
- The evaluation uses a stratified group-based split rather than a chronological time-based split. Temporal validation would provide additional evidence of performance on future orders.
- The selected prediction threshold reflects a trade-off between precision and recall.
- Some source datasets contain missing values, duplicate records, and relationship multiplicities that require careful interpretation.
- Permutation feature importance indicates predictive contribution and does not establish causal relationships.
- Predictive performance should be validated further before operational deployment.
- The current implementation uses batch data ingestion rather than a real-time streaming pipeline.

These limitations are considered when interpreting the analytical findings and assessing the system's suitability for practical business decision-making.

## 12. Repository

**GitHub:** https://github.com/Kalana1992/Perera-M.A.K.G.-268479V

This repository contains the source code, SQL scripts, documentation, model-related implementation, and application components for the CS5998 capstone project.
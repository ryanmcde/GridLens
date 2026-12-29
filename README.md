GridLens ⚡

An interactive analytics platform exploring how renewable generation and the electricity generation mix influence carbon intensity across the Great Britain electricity system.

Overview

GridLens is a Python-based data analytics project investigating the relationship between electricity generation sources, renewable energy penetration and carbon intensity in Great Britain.

The project combines electricity generation data from NESO with carbon intensity data from the Carbon Intensity API to build a daily dataset for analysis and visualisation.

An interactive Streamlit dashboard presents key metrics, generation trends and statistical relationships, providing insight into how changes in the electricity generation mix are associated with carbon emissions.

## Dashboard Preview

![GridLens Dashboard Overview](docs/images/dashboard_overview.png)

### Electricity Generation Mix

![GridLens Generation Mix Analysis](docs/images/dashboard_analysis.png)


Key Features

Automated data acquisition from NESO and the Carbon Intensity API.

Data validation, cleaning and transformation using Python and pandas.

Daily aggregation of half-hourly electricity generation and carbon intensity data.

Calculation of renewable share and gas dependency.

Statistical analysis, including correlations, linear regression and residual diagnostics.

Interactive Streamlit dashboard with KPI summaries, historical trends and analytical visualisations.

Analytical Approach

The project follows a modular data pipeline:

Data acquisition – retrieve generation and carbon intensity data from their respective APIs.

Data validation – check required fields, missing values, duplicate records and date coverage.

Data transformation – aggregate half-hourly observations into daily summaries.

Feature engineering – calculate renewable share, gas dependency and generation variability.

Statistical analysis – investigate relationships between the generation mix and carbon intensity.

Visualisation – present the results through an interactive Streamlit dashboard.

## Project Architecture

```mermaid
flowchart TD
    A["NESO Generation API"] --> C["download_data.py"]
    B["Carbon Intensity API"] --> C

    C --> D["ingestion/"]
    D --> E["Raw CSV Data"]

    E --> F["dashboard_data.py"]
    F --> G["Prepared Dataset"]

    G --> H["analysis/"]
    H --> I["Statistical Analysis"]

    G --> J["dashboard.py"]
    J --> K["Interactive Streamlit Dashboard"]

    G --> L["report/generate_report.py"]
    I --> L
    L --> M["Automated PDF Analytical Report"]
```

Data Sources and Methodology

GridLens uses two publicly available data sources:

National Energy System Operator (NESO): Electricity generation data by fuel type, including total generation and renewable generation.

Carbon Intensity API: Half-hourly electricity carbon intensity data for Great Britain, including average, maximum, minimum and forecast values.

The current analysis covers 1 January to 30 June 2026, comprising 181 daily observations.

Raw API data is downloaded programmatically using Python and stored locally as CSV files. The datasets are then processed using Pandas, with half-hourly observations aggregated into daily summaries and aligned by date.

The project calculates several derived metrics:

Renewable Share: Renewable generation as a proportion of total electricity generation.

Gas Dependency: Gas generation as a proportion of total electricity generation.

Generation Change: Daily percentage change in total electricity generation.

Carbon Intensity: Average daily electricity carbon intensity, measured in gCO₂/kWh.

These metrics form the basis of the project's statistical analysis, dashboard visualisations and automated reporting.

Key Findings

Analysis of the January–June 2026 dataset identified several strong relationships between the electricity generation mix and daily carbon intensity:

Renewable generation: A strong negative association was observed between renewable share and carbon intensity. Higher renewable penetration tended to coincide with lower daily carbon intensity.

Gas dependency: A strong positive association was observed between gas dependency and carbon intensity. Greater reliance on gas generation tended to coincide with higher daily carbon intensity.

Combined regression model: A multiple linear regression model incorporating renewable share, gas dependency and seasonal indicators achieved an R² of approximately 0.994, indicating that these variables collectively explained a substantial proportion of the observed variation in daily carbon intensity.

Variance inflation factor (VIF) analysis found no obvious severe multicollinearity. Residual diagnostics showed no clear nonlinear or repeating patterns, although some positive residual autocorrelation remained.

Model diagnostics found no obvious severe multicollinearity or clear systematic patterns in the residuals.

These findings demonstrate strong statistical relationships within the analysed dataset. They do not establish causation, and the relatively short observation period limits the extent to which the results can be generalised.

Statistical Analysis

The statistical analysis explores the relationships between renewable generation, gas dependency and daily carbon intensity.

Methods include:

Seasonal comparisons.

Correlation analysis.

Simple and multiple linear regression.

Variance inflation factor (VIF) analysis.

Regression residual diagnostics.

Lagged regression analysis.

The analysis is intended to investigate statistical relationships rather than establish causal effects.

Dashboard

The interactive Streamlit dashboard provides:

KPI overview: Average carbon intensity, renewable share, gas dependency and total generation.

Daily generation mix: Visualisation of electricity generation by fuel type.

Historical trends: Carbon intensity and generation mix over time.

Combined analysis: Renewable share, gas dependency and carbon intensity displayed together.

Regression analysis: Renewable share versus carbon intensity, including regression line, equation, Pearson correlation and (R^2).

Correlation analysis: Comparison of relationships between generation mix variables and carbon intensity, supported by interpretation.

Analytical Report

GridLens includes an automated PDF reporting pipeline that dynamically generates analytical charts, statistical tables and a formatted PDF report from the underlying dataset. The current report narrative is tailored to the January–June 2026 reporting period.

The report is generated using Python and ReportLab, drawing on the existing data processing and statistical analysis modules.

The five-page report includes:

Executive summary: Reporting period, headline KPIs and key findings.

Carbon intensity trends: Historical changes in daily electricity carbon intensity.

Electricity generation mix: Renewable contribution and gas dependency over time.

Statistical analysis: Multiple regression results, key drivers and model limitations.

Commercial recommendations: Practical implications for energy procurement, carbon exposure and operational flexibility.

The report can be regenerated using:

python -m report.generate_report

The generated PDF is saved to docs/GridLens_Analytical_Report.pdf.

[View the GridLens Analytical Report](docs/GridLens_Analytical_Report.pdf)

Technology Stack

Category

Technologies

Programming

Python

Data manipulation

pandas, NumPy

Statistical analysis

SciPy, statsmodels

Visualisation

Matplotlib

PDF Reporting

ReportLab

Dashboard

Streamlit

Data acquisition

REST APIs, requests

Version control

Git

Project Structure

GridLens/
├── analysis/
│   ├── __init__.py
│   ├── analysis.py
│   ├── daily_carbon_summary.py
│   ├── daily_generation.py
│   └── statistical_analysis.py
│
├── data/
│   └── raw/
│
├── docs/
│   ├── images/
│   │   ├── dashboard_overview.png
│   │   └── dashboard_analysis.png
│   └── GridLens_Analytical_Report.pdf
│
├── ingestion/
│   ├── __init__.py
│   ├── carbon_intensity.py
│   └── neso_generation.py
│
├── report/
│   ├── __init__.py
│   └── generate_report.py
│
├── dashboard.py
├── dashboard_data.py
├── download_data.py
├── requirements.txt
├── .gitignore
└── README.md

Installation and Usage

1. Clone the repository

git clone https://github.com/ryanmcde/GridLens.git
cd GridLens

2. Create and activate a virtual environment

python -m venv .venv

Windows PowerShell:

.\.venv\Scripts\Activate.ps1

3. Install dependencies

pip install -r requirements.txt

4. Download the source datasets

python download_data.py

This retrieves the latest configured historical data from the NESO and Carbon Intensity APIs and saves the raw datasets locally.

5. Launch the dashboard

python -m streamlit run dashboard.py

The dashboard will open in your browser.

Limitations

The current analysis covers a six-month period, so longer-term trends and seasonal patterns should be interpreted cautiously.

Statistical relationships do not establish causation.

Daily aggregation may obscure shorter-term fluctuations in electricity generation and carbon intensity.

The regression model has been evaluated on the analysed dataset; its performance on unseen data has not yet been established.

Future Development

Potential areas for further development include:

- Extending the historical dataset to investigate longer-term trends.
- Automating scheduled data updates.
- Expanding the analysis of time-lagged relationships.
- Developing predictive models and evaluating their performance on unseen data.
- Exploring additional data sources, such as weather and electricity demand.

GridLens is an independent data analytics project exploring the relationship between electricity generation and carbon intensity in Great Britain.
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

Data Sources

GridLens uses two external data sources:

NESO – electricity generation data by fuel type.

Carbon Intensity API – half-hourly electricity carbon intensity data for Great Britain.

The current analysis covers 1 January to 30 June 2026.

Raw API data is downloaded locally and excluded from version control. It can be regenerated using the data acquisition script.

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

    E --> F["Daily Data Transformation"]
    F --> G["analysis/"]

    G --> H["dashboard_data.py"]
    H --> I["dashboard.py"]
    I --> J["Interactive Streamlit Dashboard"]

    G --> K["Statistical Analysis"]
    K --> J
```

Key Findings

Analysis of the January–June 2026 dataset identified several strong relationships between the electricity generation mix and daily carbon intensity:

Renewable generation: A strong negative association was observed between renewable share and carbon intensity. Higher renewable penetration tended to coincide with lower daily carbon intensity.

Gas dependency: A strong positive association was observed between gas dependency and carbon intensity. Greater reliance on gas generation tended to coincide with higher daily carbon intensity.

Combined regression model: A multiple linear regression model achieved an (R^2) of approximately 0.994, indicating that the selected generation-mix variables explained a substantial proportion of the observed variation in daily carbon intensity.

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
├── data/
│   └── raw/
├── ingestion/
│   ├── __init__.py
│   ├── carbon_intensity.py
│   └── neso_generation.py
├── dashboard.py
├── dashboard_data.py
├── download_data.py
└── requirements.txt

Installation and Usage

1. Clone the repository

git clone [YOUR-GITHUB-REPOSITORY-URL]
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

Extending the historical dataset to investigate longer-term trends.

Automating regular data updates.

Expanding the analysis of time-lagged relationships.

Developing automated analytical reporting.

Exploring predictive modelling and out-of-sample validation.

GridLens is an independent data analytics project exploring the relationship between electricity generation and carbon intensity in Great Britain.
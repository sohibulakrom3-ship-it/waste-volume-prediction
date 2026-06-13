# Waste Volume Prediction

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![ML](https://img.shields.io/badge/ML-Scikit--learn%20%7C%20XGBoost-orange)
![API](https://img.shields.io/badge/API-FastAPI-009688)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-ff4b4b)
![License](https://img.shields.io/badge/License-Not%20specified-lightgrey)

A machine learning project for predicting municipal waste volume from weather, calendar, population density, and event features. The project includes a synthetic dataset generator, model training pipeline, evaluation reports, a Streamlit dashboard, and a FastAPI service for daily, weekly, and monthly predictions.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [API](#api)
- [Model Performance](#model-performance)
- [Dataset](#dataset)
- [Documentation](#documentation)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Overview

Waste collection demand can change because of weekends, holidays, rainfall, temperature, population density, and local events. This project uses those signals to estimate expected waste volume in tons, then converts the prediction into a simple truck fleet recommendation.

The repository is designed as an end-to-end example:

- generate or load daily waste data
- preprocess features for machine learning
- train Random Forest and XGBoost regressors
- compare model performance
- save the best model for inference
- serve predictions through a dashboard and REST API

## Features

- Daily waste volume prediction
- Weekly and monthly forecast aggregation
- Fleet recommendation based on truck capacity
- Synthetic Indonesian municipal waste dataset generator
- Random Forest and XGBoost training pipeline
- Model evaluation report with MAE, RMSE, R2, and MAPE
- Interactive Streamlit dashboard
- FastAPI endpoints with Swagger and ReDoc documentation

## Screenshots

| Dashboard | Prediction |
| --- | --- |
| ![Dashboard](docs_completed/assets/screenshot_dashboard_reference.png) | ![Daily prediction](docs_completed/assets/screenshot_prediksi_harian.png) |

| Historical Data | Model Performance |
| --- | --- |
| ![Historical data](docs_completed/assets/screenshot_history.png) | ![Model performance](docs_completed/assets/screenshot_model.png) |

## Project Structure

```text
waste-volume-prediction/
|-- api/
|   `-- main.py                       # FastAPI application
|-- dashboard/
|   `-- app.py                        # Streamlit dashboard
|-- data/
|   `-- raw/
|       `-- waste_dataset.csv         # Synthetic dataset
|-- docs/
|   |-- API_Documentation.md
|   |-- Architecture_Document.md
|   |-- Business_Requirement_Document.md
|   |-- Proposal_Proyek.md
|   |-- Software_Requirement_Specification.md
|   `-- User_Manual.md
|-- docs_completed/
|   `-- assets/                       # Report and dashboard screenshots
|-- models/
|   |-- best_model.pkl
|   |-- feature_columns.pkl
|   |-- random_forest.pkl
|   `-- xgboost.pkl
|-- reports/
|   |-- evaluation_report.md
|   |-- feature_importance.png
|   `-- prediction_comparison.png
|-- src/
|   |-- data_generator.py
|   |-- evaluate.py
|   |-- predict.py
|   |-- preprocess.py
|   |-- train_model.py
|   `-- utils.py
|-- requirements.txt
`-- README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or newer
- pip
- Git, if you clone the repository from GitHub

### Installation

Clone the repository:

```bash
git clone <repository-url>
cd waste-volume-prediction
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS or Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### 1. Train the Models

Run the training pipeline:

```bash
python src/train_model.py
```

The script will:

- generate `data/raw/waste_dataset.csv` if it does not exist
- preprocess the dataset
- train Random Forest and XGBoost models
- save trained models to `models/`
- generate evaluation artifacts in `reports/`

### 2. Run the Dashboard

```bash
streamlit run dashboard/app.py
```

Open the dashboard at:

```text
http://localhost:8501
```

### 3. Run the API Server

```bash
uvicorn api.main:app --reload
```

Open the API documentation at:

```text
http://localhost:8000/docs
http://localhost:8000/redoc
```

### 4. Run a Prediction Example

```bash
python src/predict.py
```

## API

Base URL:

```text
http://localhost:8000
```

Available endpoints:

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | API metadata |
| `GET` | `/health` | Model and service health check |
| `POST` | `/predict/daily` | Predict waste volume for one day |
| `POST` | `/predict/weekly` | Predict waste volume for seven days |
| `POST` | `/predict/monthly` | Predict waste volume for thirty days |

Example request:

```bash
curl -X POST "http://localhost:8000/predict/daily" \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2025-06-15",
    "temperature": 30.5,
    "rainfall": 5.0,
    "humidity": 75.0,
    "holiday": 0,
    "weekend": 1,
    "population_density": 9500.0,
    "event_level": 2
  }'
```

Example response:

```json
{
  "prediction_type": "daily",
  "date": "2025-06-15",
  "predicted_waste_volume": 85.23,
  "unit": "tons",
  "fleet_recommendation": {
    "trucks_needed": 11,
    "truck_capacity": 8.0,
    "total_capacity": 88.0,
    "utilization_rate": 96.85
  }
}
```

For more details, see [docs/API_Documentation.md](docs/API_Documentation.md).

## Model Performance

The current trained model is selected by the lowest RMSE on the test set. Based on the generated evaluation report:

| Model | MAE | RMSE | R2 | MAPE |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | 6.1334 | 7.8186 | 0.6406 | 7.22% |
| XGBoost | 5.9872 | 7.5594 | 0.6640 | 7.05% |

Current best model: **XGBoost**

Top feature importances from the latest report:

| Rank | Feature | Importance |
| ---: | --- | ---: |
| 1 | `event_level` | 0.4167 |
| 2 | `holiday` | 0.2124 |
| 3 | `weekend` | 0.2094 |
| 4 | `day_of_week` | 0.0327 |
| 5 | `year` | 0.0264 |

Full report: [reports/evaluation_report.md](reports/evaluation_report.md)

## Dataset

The default dataset is synthetic and covers daily records from `2020-01-01` to `2024-12-31`. It includes:

- date
- temperature
- rainfall
- humidity
- holiday flag
- weekend flag
- population density
- event level
- waste volume target

You can replace `data/raw/waste_dataset.csv` with real data as long as the required columns remain compatible with the preprocessing and prediction pipeline.

## Documentation

Additional documentation is available in the `docs/` directory:

| Document | Purpose |
| --- | --- |
| [Proposal_Proyek.md](docs/Proposal_Proyek.md) | Project proposal |
| [Business_Requirement_Document.md](docs/Business_Requirement_Document.md) | Business requirements |
| [Software_Requirement_Specification.md](docs/Software_Requirement_Specification.md) | Software requirements |
| [Architecture_Document.md](docs/Architecture_Document.md) | System architecture |
| [User_Manual.md](docs/User_Manual.md) | User guide |
| [API_Documentation.md](docs/API_Documentation.md) | API reference |

## Roadmap

- Add automated tests for preprocessing, prediction, dashboard helpers, and API endpoints
- Add Docker support for easier deployment
- Add configuration files for environment-specific settings
- Add confidence intervals for prediction results
- Add model monitoring and scheduled retraining
- Support real municipal datasets and external weather data sources

## Contributing

Contributions are welcome. A simple workflow:

1. Fork the repository
2. Create a feature branch
3. Make a focused change
4. Run the relevant checks or scripts
5. Open a pull request with a clear description

Recommended contribution standards:

- Keep changes small and reviewable
- Follow the existing Python style
- Add or update documentation when behavior changes
- Include tests when adding new logic
- Avoid committing generated cache files or local virtual environments

## License

No license file is currently included. Add a `LICENSE` file before publishing this repository as open source so users know how they are allowed to use, copy, modify, and distribute the project.

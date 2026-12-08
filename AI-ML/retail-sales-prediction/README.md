# Retail Sales Prediction

## Problem Statement

Retail businesses generate large amounts of sales data but often lack an effective way to understand and predict the sales value of individual orders. This makes it difficult to estimate revenue and make informed business decisions.

The objective of this project is to develop a machine learning model that predicts the sales value of an order using historical retail data, including product category, quantity, discount, region and other relevant order details.

## Project Objectives

1. Analyze historical retail sales data.
2. Identify factors that influence sales.
3. Build a machine learning regression model to predict sales.
4. Evaluate model performance using MAE, RMSE and R2.
5. Expose the trained model through a simple prediction API.

**Expected outcome:** A working machine learning application that accepts order details and predicts the expected sales value.

**Target users:** Retail business owners, sales managers and business analysts.

## Dataset

Place `Sample_Superstore.csv` in `data/`. The project uses `Sales` as the target and excludes `Profit` and identifiers to avoid target leakage.

## Project Structure

```text
retail-sales-prediction/
|-- data/
|   `-- Sample_Superstore.csv
|-- models/
|-- app/
|   `-- main.py
|-- notebooks/
|   `-- retail_sales_prediction.ipynb
|-- train_model.py
|-- requirements.txt
`-- README.md
```

## Setup

```powershell
python -m pip install -r requirements.txt
```

## Train the Model

```powershell
python train_model.py
```

For an explained end-to-end workflow, open the structured notebook:

```powershell
jupyter notebook notebooks/retail_sales_prediction.ipynb
```

The script creates:

- `models/sales_model.joblib` - preprocessing and regression pipeline
- `models/metrics.json` - MAE, RMSE and R2 scores

## Run the Prediction API

```powershell
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

### Example Prediction Request

```json
{
  "segment": "Consumer",
  "region": "Central",
  "category": "Office Supplies",
  "sub_category": "Paper",
  "ship_mode": "Standard Class",
  "quantity": 2,
  "discount": 0.2
}
```

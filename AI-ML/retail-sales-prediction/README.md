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

Place `Sample_Superstore.csv` in `data/`. The model predicts `Sales`. The earlier model used only broad order characteristics and could not distinguish the unit prices of individual products. The improved model learns product unit prices from the training split, then applies quantity and discount. `Profit` and row/order identifiers are not used.

## Project Structure

```text
retail-sales-prediction/
|-- data/
|   `-- Sample_Superstore.csv
|-- models/
|-- app/
|   |-- main.py
|   `-- predictor.py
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

- `models/sales_model.joblib` - fitted product unit-price predictor
- `models/metrics.json` - MAE, RMSE, R2, and known-product coverage

Using the checked-in dataset and the fixed random 80/20 row split (random state 42), the product-aware model achieved **R2 0.974**, **MAE $13.23**, and **RMSE $116.75**, with **98.1%** of test rows for product IDs seen during training. This estimates performance on a mostly known catalog; it is not an unseen-product score. When entire product IDs were held out, R2 was **0.290**. New-product predictions use a sub-category fallback, which is less accurate. See both results in `models/metrics.json`.

## Run the Prediction API

```powershell
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

### Example Prediction Request

```json
{
  "product_id": "OFF-PA-10000174",
  "sub_category": "Paper",
  "quantity": 2,
  "discount": 0.2
}
```

Use the product ID from the dataset. For unseen product IDs, the model falls back to the training median for the product sub-category, then to the overall training median unit price.

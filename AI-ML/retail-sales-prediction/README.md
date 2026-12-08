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

Place `Sample_Superstore.csv` in `data/`. The model predicts `Sales` from order, product, quantity, discount, and date features. It does not use `Profit`, transaction identifiers, or values derived from `Sales`. Product ID and name help for familiar products; unseen categories are ignored by the encoder.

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

- `models/sales_model.joblib` - fitted Random Forest pipeline
- `models/metrics.json` - random, unseen-product, and future-date MAE/RMSE/R2

The fixed-seed evaluation results are approximately **R2 0.567** on random rows, **0.252** when product IDs are held out, **0.392** when product names are held out, and **0.625** on the latest order dates. The previous R2 of 0.974 came from deriving product unit prices from training `Sales`; that target-derived lookup worked for repeated products but was not suitable evidence of cold-start performance, so it has been removed. The current model does not reach R2 0.8 on unseen items. The dataset lacks independent catalog prices and product specifications; better new-product predictions require those real-world features, not more tuning of this split.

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
  "product_id": "OFF-PA-10000174",
  "product_name": "Message Book, Wirebound, Four 5 1/2\" X 4\" Forms/Pg., 200 Dupl. Sets/Book",
  "quantity": 2,
  "discount": 0.2,
  "order_month": 1,
  "order_year": 2023
}
```

`order_month` and `order_year` are optional. Product ID/name may be new; unknown values are handled by the encoder, but predictions for products with no training examples or catalog price data will be less reliable.

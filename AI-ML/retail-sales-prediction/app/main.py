from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.predictor import prepare_features


ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "sales_model.joblib"


class SalesPredictionInput(BaseModel):
    segment: str = Field(..., description="Customer segment")
    region: str = Field(..., description="Sales region")
    category: str = Field(..., description="Product category")
    sub_category: str = Field(..., description="Product sub-category")
    ship_mode: str = Field(..., description="Shipping mode")
    product_id: str = Field(..., description="Product ID; unseen values are accepted")
    product_name: str = Field(..., description="Product name")
    quantity: int = Field(..., ge=1, description="Number of units")
    discount: float = Field(..., ge=0, lt=1, description="Discount between 0 and 1")
    order_month: int | None = Field(default=None, ge=1, le=12)
    order_year: int | None = Field(default=None, ge=1900, le=2100)


class SalesPredictionOutput(BaseModel):
    predicted_sales: float


app = FastAPI(
    title="Retail Sales Prediction API",
    description="Predict the sales value of a retail order.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict", response_model=SalesPredictionOutput)
def predict(input_data: SalesPredictionInput) -> SalesPredictionOutput:
    if not MODEL_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Model not found. Run 'python train_model.py' first.",
        )

    model = joblib.load(MODEL_PATH)
    order = prepare_features(pd.DataFrame([input_data.model_dump()]))
    predicted_sales = float(model.predict(order)[0])
    return SalesPredictionOutput(predicted_sales=predicted_sales)

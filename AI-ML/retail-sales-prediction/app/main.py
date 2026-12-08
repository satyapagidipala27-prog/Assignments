from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.predictor import ProductUnitPriceRegressor


ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "sales_model.joblib"


class SalesPredictionInput(BaseModel):
    product_id: str = Field(..., min_length=1, description="Product ID from the dataset")
    sub_category: str = Field(..., description="Product sub-category")
    quantity: int = Field(..., ge=1, description="Number of units")
    discount: float = Field(..., ge=0, lt=1, description="Discount between 0 and 1")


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

    model: ProductUnitPriceRegressor = joblib.load(MODEL_PATH)
    order = pd.DataFrame([input_data.model_dump()])
    predicted_sales = float(model.predict(order)[0])
    return SalesPredictionOutput(predicted_sales=predicted_sales)

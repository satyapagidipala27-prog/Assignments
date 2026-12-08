import json
from pathlib import Path

import joblib
import pandas as pd
from app.predictor import ProductUnitPriceRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Sample_Superstore.csv"
MODEL_PATH = ROOT / "models" / "sales_model.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"


def main() -> None:
    data = pd.read_csv(DATA_PATH, encoding="latin1")

    data = data.rename(
        columns={
            "Segment": "segment",
            "Region": "region",
            "Category": "category",
            "Sub-Category": "sub_category",
            "Product ID": "product_id",
            "Quantity": "quantity",
            "Discount": "discount",
            "Sales": "sales",
        }
    )

    feature_columns = [
        "product_id",
        "sub_category",
        "quantity",
        "discount",
    ]
    X = data[feature_columns]
    y = data["sales"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    model = ProductUnitPriceRegressor()
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    group_splitter = GroupShuffleSplit(
        n_splits=1, test_size=0.20, random_state=42
    )
    group_train_indices, group_test_indices = next(
        group_splitter.split(X, y, groups=X["product_id"])
    )
    unseen_product_model = ProductUnitPriceRegressor()
    unseen_product_model.fit(
        X.iloc[group_train_indices], y.iloc[group_train_indices]
    )
    unseen_product_predictions = unseen_product_model.predict(
        X.iloc[group_test_indices]
    )
    unseen_product_target = y.iloc[group_test_indices]

    metrics = {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
        "training_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "validation_method": "Random 80/20 row split; repeated products may be in both sets.",
        "known_product_coverage": float(
            X_test["product_id"].astype(str).isin(model.product_unit_prices_).mean()
        ),
        "unseen_product_validation": {
            "mae": float(
                mean_absolute_error(unseen_product_target, unseen_product_predictions)
            ),
            "rmse": float(
                mean_squared_error(
                    unseen_product_target, unseen_product_predictions
                )
                ** 0.5
            ),
            "r2": float(
                r2_score(unseen_product_target, unseen_product_predictions)
            ),
            "validation_method": "20% of product IDs held out from training.",
        },
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Saved model to {MODEL_PATH}")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()

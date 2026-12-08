import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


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
            "Ship Mode": "ship_mode",
            "Quantity": "quantity",
            "Discount": "discount",
            "Sales": "sales",
        }
    )

    feature_columns = [
        "segment",
        "region",
        "category",
        "sub_category",
        "ship_mode",
        "quantity",
        "discount",
    ]
    X = data[feature_columns]
    y = data["sales"]

    categorical_columns = [
        "segment",
        "region",
        "category",
        "sub_category",
        "ship_mode",
    ]
    numerical_columns = ["quantity", "discount"]

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    numerical_pipeline = Pipeline(
        steps=[("imputer", SimpleImputer(strategy="median"))]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", categorical_pipeline, categorical_columns),
            ("numerical", numerical_pipeline, numerical_columns),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "regressor",
                RandomForestRegressor(
                    n_estimators=200,
                    random_state=42,
                    n_jobs=-1,
                    min_samples_leaf=2,
                ),
            ),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    metrics = {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
        "training_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Saved model to {MODEL_PATH}")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()

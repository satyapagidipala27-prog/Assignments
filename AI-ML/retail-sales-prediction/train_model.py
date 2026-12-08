import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split

from app.predictor import build_model, prepare_features


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Sample_Superstore.csv"
MODEL_PATH = ROOT / "models" / "sales_model.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"


def evaluate_model(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
) -> dict[str, float]:
    model = build_model()
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    return {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
        "training_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
    }


def main() -> None:
    data = pd.read_csv(DATA_PATH, encoding="latin1").rename(
        columns={
            "Segment": "segment",
            "Region": "region",
            "Category": "category",
            "Sub-Category": "sub_category",
            "Ship Mode": "ship_mode",
            "Product ID": "product_id",
            "Product Name": "product_name",
            "Order Date": "order_date",
            "Quantity": "quantity",
            "Discount": "discount",
            "Sales": "sales",
        }
    )
    order_dates = pd.to_datetime(data["order_date"], dayfirst=True, errors="coerce")
    data["order_month"] = order_dates.dt.month
    data["order_year"] = order_dates.dt.year
    X = prepare_features(data)
    y = data["sales"]

    random_train_indices, random_test_indices = train_test_split(
        data.index, test_size=0.20, random_state=42
    )
    random_split_metrics = evaluate_model(
        X.loc[random_train_indices],
        X.loc[random_test_indices],
        y.loc[random_train_indices],
        y.loc[random_test_indices],
    )
    random_split_metrics["validation_method"] = (
        "Random 80/20 row split; products may appear in both sets."
    )

    grouped_metrics = {}
    for column, metric_name in [
        ("product_id", "unseen_product_id"),
        ("product_name", "unseen_product_name"),
    ]:
        splitter = GroupShuffleSplit(
            n_splits=1, test_size=0.20, random_state=42
        )
        train_indices, test_indices = next(
            splitter.split(X, y, groups=data[column])
        )
        grouped_metrics[metric_name] = evaluate_model(
            X.iloc[train_indices],
            X.iloc[test_indices],
            y.iloc[train_indices],
            y.iloc[test_indices],
        )
        grouped_metrics[metric_name]["validation_method"] = (
            f"20% of unique {column.replace('_', ' ')} values held out."
        )

    date_cutoff = order_dates.quantile(0.80)
    time_train_indices = data.index[order_dates <= date_cutoff]
    time_test_indices = data.index[order_dates > date_cutoff]
    time_metrics = evaluate_model(
        X.loc[time_train_indices],
        X.loc[time_test_indices],
        y.loc[time_train_indices],
        y.loc[time_test_indices],
    )
    time_metrics["validation_method"] = (
        f"Latest 20% of order dates held out after {date_cutoff.date()}."
    )

    metrics = {
        "random_split": random_split_metrics,
        "unseen_product_validation": grouped_metrics,
        "future_orders_validation": time_metrics,
        "features": [
            "segment",
            "region",
            "category",
            "sub_category",
            "ship_mode",
            "product_id",
            "product_name",
            "quantity",
            "discount",
            "order_month",
            "order_year",
            "quantity_after_discount",
        ],
        "leakage_note": (
            "No Sales-derived features are used. Product IDs and names are "
            "categorical inputs; unseen categories are ignored by the encoder."
        ),
    }

    final_model = build_model()
    final_model.fit(X, y)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_model, MODEL_PATH, compress=3)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Saved model to {MODEL_PATH}")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()

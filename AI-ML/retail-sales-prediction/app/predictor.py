import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


CATEGORICAL_FEATURES = [
    "segment",
    "region",
    "category",
    "sub_category",
    "ship_mode",
    "product_id",
    "product_name",
]
NUMERICAL_FEATURES = [
    "quantity",
    "discount",
    "order_month",
    "order_year",
    "quantity_after_discount",
]
FEATURE_COLUMNS = CATEGORICAL_FEATURES + NUMERICAL_FEATURES
INPUT_COLUMNS = [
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
]


def prepare_features(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = set(INPUT_COLUMNS).difference(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required feature columns: {sorted(missing_columns)}")

    features = data[INPUT_COLUMNS].copy()
    features["quantity_after_discount"] = (
        pd.to_numeric(features["quantity"], errors="coerce")
        * (1 - pd.to_numeric(features["discount"], errors="coerce"))
    )
    return features[FEATURE_COLUMNS]


def build_model() -> Pipeline:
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
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
            ("numerical", numerical_pipeline, NUMERICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "regressor",
                RandomForestRegressor(
                    n_estimators=160,
                    min_samples_leaf=2,
                    max_features=1.0,
                    n_jobs=-1,
                    random_state=42,
                ),
            ),
        ]
    )

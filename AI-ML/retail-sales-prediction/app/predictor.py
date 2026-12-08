from __future__ import annotations

import numpy as np
import pandas as pd


class ProductUnitPriceRegressor:
    """Estimate sales from a training-derived product unit price."""

    required_columns = {"product_id", "sub_category", "quantity", "discount"}

    def fit(self, X: pd.DataFrame, y: pd.Series) -> ProductUnitPriceRegressor:
        self._validate_columns(X)
        if len(X) != len(y) or len(X) == 0:
            raise ValueError("X and y must contain the same non-zero number of rows.")

        quantity, discount = self._validated_order_values(X)
        sales = np.asarray(y, dtype=float)
        if not np.isfinite(sales).all():
            raise ValueError("Sales targets must be finite numeric values.")

        unit_prices = sales / (quantity * (1 - discount))
        training_prices = pd.DataFrame(
            {
                "product_id": X["product_id"].astype(str).to_numpy(),
                "sub_category": X["sub_category"].astype(str).to_numpy(),
                "unit_price": unit_prices,
            }
        )

        self.product_unit_prices_ = (
            training_prices.groupby("product_id")["unit_price"].median().to_dict()
        )
        self.sub_category_unit_prices_ = (
            training_prices.groupby("sub_category")["unit_price"].median().to_dict()
        )
        self.global_unit_price_ = float(np.median(unit_prices))
        self.is_fitted_ = True
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not getattr(self, "is_fitted_", False):
            raise ValueError("Model must be fitted before making predictions.")
        self._validate_columns(X)
        quantity, discount = self._validated_order_values(X)

        product_ids = X["product_id"].astype(str)
        sub_categories = X["sub_category"].astype(str)
        unit_prices = product_ids.map(self.product_unit_prices_)
        unit_prices = unit_prices.fillna(sub_categories.map(self.sub_category_unit_prices_))
        unit_prices = unit_prices.fillna(self.global_unit_price_)
        return unit_prices.to_numpy(dtype=float) * quantity * (1 - discount)

    @classmethod
    def _validate_columns(cls, X: pd.DataFrame) -> None:
        missing = cls.required_columns.difference(X.columns)
        if missing:
            raise ValueError(f"Missing required feature columns: {sorted(missing)}")

    @staticmethod
    def _validated_order_values(X: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        quantity = pd.to_numeric(X["quantity"], errors="coerce").to_numpy(dtype=float)
        discount = pd.to_numeric(X["discount"], errors="coerce").to_numpy(dtype=float)
        if (
            not np.isfinite(quantity).all()
            or (quantity < 1).any()
            or not np.isfinite(discount).all()
            or (discount < 0).any()
            or (discount >= 1).any()
        ):
            raise ValueError("Quantity must be >= 1 and discount must be in [0, 1).")
        return quantity, discount

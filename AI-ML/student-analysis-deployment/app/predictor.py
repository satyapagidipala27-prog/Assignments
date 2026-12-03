import joblib
import json
import pandas as pd
from pathlib import Path
import sklearn.compose._column_transformer as column_transformer

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Compatibility for pipelines trained with scikit-learn 1.6.1.
if not hasattr(column_transformer, "_RemainderColsList"):
    column_transformer._RemainderColsList = type(
        "_RemainderColsList",
        (list,),
        {},
    )

model = joblib.load(PROJECT_ROOT / "models" / "student_model.pkl")

with open(PROJECT_ROOT / "models" / "feature_columns.json", "r") as file:
    feature_columns = json.load(file)


def predict_student_grade(student_data):

    # Convert input dictionary into DataFrame
    input_df = pd.DataFrame([student_data])

    # Maintain training feature order
    input_df = input_df[feature_columns]

    # Generate prediction
    prediction = model.predict(input_df)

    return round(float(prediction[0]), 2)

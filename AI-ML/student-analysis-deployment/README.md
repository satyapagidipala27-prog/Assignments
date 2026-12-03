# Student Performance Prediction API

A machine learning application that predicts a student's final academic grade using demographic, family, academic, and lifestyle information.

The trained machine learning model is served through a REST API built with **FastAPI** and can be run locally or inside a **Docker** container.

## 1. Project Overview

This project uses the UCI Student Performance dataset to predict the final mathematics grade (`G3`).

The model uses 30 input features. Earlier examination grades (`G1` and `G2`) are deliberately excluded so that the prediction does not depend on those examination results.

### Technology Stack

- Python 3.13
- Pandas and NumPy
- Scikit-learn
- Joblib
- FastAPI
- Pydantic
- Uvicorn
- Pytest
- Docker

## 2. Project Structure

```text
student-analysis-deployment/
├── app/
│   ├── __init__.py
│   ├── explore.py
│   ├── logger.py
│   ├── main.py
│   ├── predictor.py
│   └── schemas.py
├── models/
│   ├── feature_columns.json
│   └── student_model.pkl
├── tests/
│   └── test_api.py
├── data/
├── logs/
├── .dockerignore
├── Dockerfile
├── requirements.txt
└── README.md
```

### Important Files

| File | Purpose |
|---|---|
| `app/main.py` | Defines the FastAPI application and API endpoints |
| `app/schemas.py` | Validates incoming student information using Pydantic |
| `app/predictor.py` | Loads the trained model and generates predictions |
| `app/logger.py` | Configures application logging |
| `models/student_model.pkl` | Saved machine learning pipeline |
| `models/feature_columns.json` | Maintains the feature order used during training |
| `tests/test_api.py` | Contains API tests |
| `Dockerfile` | Defines the Docker image |
| `requirements.txt` | Lists Python dependencies |

## 3. Machine Learning Model

The project uses a trained Random Forest Regression model.

The training workflow included:

1. Dataset loading and exploration.
2. Data preprocessing.
3. Numerical feature scaling.
4. Categorical feature encoding.
5. Train-test splitting.
6. Comparison of regression algorithms.
7. Model evaluation and selection.
8. Saving the complete preprocessing and prediction pipeline.

### Model Evaluation

| Metric | Result |
|---|---:|
| MAE | 2.9938 |
| RMSE | 3.7508 |
| R² Score | 0.3139 |

The model achieved an R² score of approximately 0.314 on the held-out test set. Predictions should therefore be treated as estimates rather than guaranteed academic outcomes.

The saved pipeline includes preprocessing and model prediction, so a separate preprocessing implementation is not required when serving predictions.

## 4. Prerequisites

Before running the project, install:

- Python 3.13
- pip
- Git (if cloning the repository)
- Docker Desktop (only if running with Docker)

The trained model artifacts must be present in the `models/` directory.

## 5. Run the Application Locally

### Step 1: Clone the repository

```powershell
git clone https://github.com/satyapagidipala27-prog/Assignments.git
cd Assignments/AI-ML/student-analysis-deployment
```



### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Start the API

From the project root:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### Step 5: Open API documentation

FastAPI automatically provides interactive Swagger documentation at:

`http://127.0.0.1:8000/docs`

The root endpoint is available at `http://127.0.0.1:8000/`.

## 6. API Endpoints

### `GET /`

Checks whether the API is running.

Example response:

```json
{
  "message": "Student Performance Prediction API is running"
}
```

### `POST /predict`

Predicts a student's final mathematics grade using the supplied student information.

Request content type: `application/json`

Example request body:

```json
{
  "school": "GP",
  "sex": "F",
  "age": 18,
  "address": "U",
  "famsize": "GT3",
  "Pstatus": "A",
  "Medu": 4,
  "Fedu": 4,
  "Mjob": "at_home",
  "Fjob": "teacher",
  "reason": "course",
  "guardian": "mother",
  "traveltime": 2,
  "studytime": 2,
  "failures": 0,
  "schoolsup": "yes",
  "famsup": "no",
  "paid": "no",
  "activities": "no",
  "nursery": "yes",
  "higher": "yes",
  "internet": "yes",
  "romantic": "no",
  "famrel": 4,
  "freetime": 3,
  "goout": 4,
  "Dalc": 1,
  "Walc": 1,
  "health": 3,
  "absences": 6
}
```

Example response:

```json
{
  "predicted_final_grade": 9.97
}
```

This is an example prediction for the sample input above. Actual predictions depend on the supplied student information.

### Input Validation

Pydantic validates incoming request data.

| Field | Allowed range |
|---|---|
| `age` | 15–22 |
| `Medu`, `Fedu` | 0–4 |
| `traveltime`, `studytime` | 1–4 |
| `failures` | 0–4 |
| `famrel`, `freetime`, `goout` | 1–5 |
| `Dalc`, `Walc`, `health` | 1–5 |
| `absences` | 0 or greater |

All remaining fields are required strings. Categorical values should match the categories used in the training dataset for meaningful predictions. Invalid or missing fields result in an HTTP `422 Unprocessable Entity` response.

## 7. Logging

The application uses Python's built-in logging module. Logs are written to `logs/app.log` and printed to the console.

The middleware records:

- Incoming HTTP method and request path.
- HTTP response status.
- Request processing duration.
- Request failures.

Prediction events are also logged. The application does not log the complete student request payload.

To view logs while running locally, monitor the terminal where Uvicorn is running.

## 8. Run Tests

The project uses Pytest and FastAPI's TestClient. From the project root, execute:

```bash
python -m pytest tests/ -v
```

The test suite checks:

1. Root endpoint returns HTTP 200.
2. Valid prediction request returns HTTP 200.
3. Invalid age returns HTTP 422.
4. Missing required field returns HTTP 422.

## 9. Run Using Docker

Docker runs the application in an isolated container.

### Step 1: Build the Docker image

From the project root:

```bash
docker build -t student-analysis-api .
```

### Step 2: Start the container

```bash
docker run -d -p 8000:8000 --name student-analysis-api student-analysis-api
```

### Step 3: Verify the container

```bash
docker ps
```

### Step 4: Access the API

- API root: `http://localhost:8000/`
- Swagger documentation: `http://localhost:8000/docs`

Use the `/predict` endpoint in Swagger to submit student information and receive a prediction.

### Step 5: View container logs

```bash
docker logs student-analysis-api
```

To continuously monitor logs:

```bash
docker logs -f student-analysis-api
```

Press `Ctrl + C` to stop following the logs. This does not stop the container.

### Step 6: Stop and remove the container

```bash
docker stop student-analysis-api
docker rm student-analysis-api
```

To rebuild the image after changing application code:

```bash
docker build -t student-analysis-api .
```

Remove the old container before creating a new one with the same name.

## 10. Model Artifacts and Dataset

The application requires these two files:

```text
models/
├── student_model.pkl
└── feature_columns.json
```

Both files must be available before starting the API. The original training dataset is not required to run predictions because the trained pipeline is already saved. The dataset is required only if you intend to repeat the model training and evaluation workflow.

Dataset source: [UCI Student Performance Dataset](https://archive.ics.uci.edu/dataset/320/student+performance)

## 11. Notes for Developers

- Run commands from the project root directory.
- Keep `student_model.pkl` and `feature_columns.json` together in the `models/` directory.
- Maintain the feature order stored in `feature_columns.json`.
- Use the compatible scikit-learn version specified in `requirements.txt` when loading the saved model.
- Do not remove the model artifacts when building or deploying the application.
- The Docker image copies the application and model artifacts. The dataset and tests are excluded from the Docker build context through `.dockerignore`.

## 12. Future Improvements

Potential enhancements include:

- Add automated model retraining.
- Introduce model versioning.
- Add API authentication.
- Implement CI/CD automation.
- Add monitoring for prediction quality and model drift.
- Deploy the container to a cloud platform.

---

**Project:** Student Performance Prediction API

**Framework:** FastAPI

**Model:** Random Forest Regression

**Deployment:** Docker

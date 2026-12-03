import time

from fastapi import FastAPI, Request
from app.schemas import StudentInput
from app.predictor import predict_student_grade
from app.logger import logger

app = FastAPI(
    title="Student Performance Prediction API",
    description="API to predict student final grades using Machine Learning",
    version="1.0.0"
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    logger.info(
        "Incoming request: %s %s",
        request.method,
        request.url.path,
    )

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Request failed: %s %s",
            request.method,
            request.url.path,
        )
        raise

    duration = time.perf_counter() - start_time
    logger.info(
        "Request completed: %s %s | Status: %s | Duration: %.4fs",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )
    return response


@app.get("/")
def home():
    logger.info("Home endpoint accessed")
    return {
        "message": "Student Performance Prediction API is running"
    }


@app.post("/predict")
def predict(student: StudentInput):
    logger.info("Student prediction requested")

    student_data = student.model_dump()

    prediction = predict_student_grade(student_data)

    logger.info("Prediction completed successfully: %.2f", prediction)
    return {
        "predicted_final_grade": prediction
    }
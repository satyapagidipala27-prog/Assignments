from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

valid_student = {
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
    "absences": 6,
}


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_valid_prediction():
    response = client.post("/predict", json=valid_student)

    assert response.status_code == 200
    result = response.json()
    assert "predicted_final_grade" in result
    assert isinstance(result["predicted_final_grade"], (int, float))


def test_invalid_age():
    student = valid_student.copy()
    student["age"] = -5

    response = client.post("/predict", json=student)

    assert response.status_code == 422


def test_missing_field():
    student = valid_student.copy()
    del student["age"]

    response = client.post("/predict", json=student)

    assert response.status_code == 422

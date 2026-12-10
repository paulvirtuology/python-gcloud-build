# tests/test_main.py
from app.main import app

def test_hello_endpoint():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["message"] == "Hello, Google Cloud Build!"
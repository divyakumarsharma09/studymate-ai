from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert "running" in response.json()["message"]


def test_unknown_conversation_returns_404():
    assert client.get("/conversations/99999999").status_code == 404


def test_summarize_needs_exactly_one_source():
    both = client.post("/summarize", json={"text": "a", "doc_id": "b"})
    neither = client.post("/summarize", json={})
    assert both.status_code == 400
    assert neither.status_code == 400


def test_summarize_rejects_a_bad_length():
    response = client.post("/summarize", json={"text": "hello", "length": "huge"})
    assert response.status_code == 422


def test_quiz_rejects_too_many_questions():
    response = client.post("/quiz", json={"topic": "Scrum", "count": 20})
    assert response.status_code == 422


def test_study_needs_exactly_one_source():
    response = client.post("/study", json={"mode": "explain", "topic": "a", "text": "b"})
    assert response.status_code == 400


def test_code_endpoint_needs_code():
    response = client.post("/code", json={"task": "explain"})
    assert response.status_code == 400


def test_image_rejects_files_that_are_not_images():
    files = {"file": ("notes.png", b"this is not an image", "image/png")}
    response = client.post("/image", files=files, data={"task": "describe", "question": ""})
    assert response.status_code == 400


def test_upload_pdf_rejects_other_file_types():
    files = {"file": ("notes.txt", b"hello", "text/plain")}
    response = client.post("/upload-pdf", files=files)
    assert response.status_code == 400


def test_summarize_returns_the_summary(monkeypatch):
    monkeypatch.setattr("backend.main.summarize", lambda text, length: "FAKE SUMMARY")
    response = client.post("/summarize", json={"text": "Some notes", "length": "short"})
    assert response.status_code == 200
    assert response.json() == {"length": "short", "summary": "FAKE SUMMARY"}


def test_model_failure_becomes_a_502(monkeypatch):
    def broken(text, length):
        raise RuntimeError("model is down")

    monkeypatch.setattr("backend.main.summarize", broken)
    response = client.post("/summarize", json={"text": "Some notes", "length": "short"})
    assert response.status_code == 502
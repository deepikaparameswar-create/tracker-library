
from fastapi.testclient import TestClient

from app import services
from app.main import app

client = TestClient(app)


def setup_function() -> None:
    services.records.clear()
    services.next_id = 1


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_record() -> None:
    response = client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "description": "New laptop required",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["status"] == "new"
    assert data["title"] == "Laptop Request"
    assert data["created_at"].endswith("Z")


def test_create_record_trims_whitespace() -> None:
    response = client.post(
        "/records",
        json={
            "title": "  Laptop Request  ",
            "owner": "  Deepika  ",
            "category": "hardware",
        },
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Laptop Request"
    assert response.json()["owner"] == "Deepika"


def test_create_record_invalid_title() -> None:
    response = client.post(
        "/records",
        json={
            "title": "AB",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    assert response.status_code == 422


def test_create_record_unknown_field() -> None:
    response = client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
            "extra": "not allowed",
        },
    )
    assert response.status_code == 422


def test_list_records() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.get("/records")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1


def test_get_record() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.get("/records/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_missing_record() -> None:
    response = client.get("/records/999")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_patch_record() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.patch(
        "/records/1",
        json={"title": "Updated Laptop Request"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Laptop Request"


def test_empty_patch() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.patch("/records/1", json={})
    assert response.status_code == 422


def test_transition_record() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.post(
        "/records/1/transition",
        json={"status": "in_review"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_review"


def test_illegal_transition() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.post(
        "/records/1/transition",
        json={"status": "fulfilled"},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "illegal_transition"


def test_unknown_path() -> None:
    response = client.get("/unknown")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_method_not_allowed() -> None:
    response = client.post("/health")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_patch_null_value() -> None:
    client.post(
        "/records",
        json={
            "title": "Laptop Request",
            "owner": "Deepika",
            "category": "hardware",
        },
    )
    response = client.patch("/records/1", json={"title": None})
    assert response.status_code == 422

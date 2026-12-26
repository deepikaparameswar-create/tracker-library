from datetime import datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def create_test_record() -> dict:
    unique = uuid4().hex[:8]

    response = client.post(
        "/records",
        json={
            "title": f"Laptop {unique}",
            "description": "New laptop required",
            "owner": "Deepika",
            "category": "hardware",
        },
    )

    assert response.status_code == 201
    return response.json()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_record() -> None:
    record = create_test_record()

    assert record["id"] > 0
    assert record["status"] == "new"
    assert record["title"].startswith("Laptop ")
    assert datetime.fromisoformat(record["created_at"]).tzinfo is not None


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
    record = create_test_record()

    response = client.get(
        "/records",
        params={"q": record["title"]},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert any(item["id"] == record["id"] for item in data["items"])


def test_get_record() -> None:
    record = create_test_record()

    response = client.get(f"/records/{record['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == record["id"]


def test_get_missing_record() -> None:
    response = client.get("/records/999999999")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_patch_record() -> None:
    record = create_test_record()

    response = client.patch(
        f"/records/{record['id']}",
        json={"title": "Updated Laptop Request"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Laptop Request"


def test_empty_patch() -> None:
    record = create_test_record()

    response = client.patch(
        f"/records/{record['id']}",
        json={},
    )
    assert response.status_code == 422


def test_transition_record() -> None:
    record = create_test_record()

    response = client.post(
        f"/records/{record['id']}/transition",
        json={"status": "in_review"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_review"


def test_illegal_transition() -> None:
    record = create_test_record()

    response = client.post(
        f"/records/{record['id']}/transition",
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
    record = create_test_record()

    response = client.patch(
        f"/records/{record['id']}",
        json={"title": None},
    )
    assert response.status_code == 422

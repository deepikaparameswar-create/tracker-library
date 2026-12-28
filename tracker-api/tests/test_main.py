
import os
from collections.abc import Iterator
from datetime import datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    username = os.getenv("SEED_ADMIN_USERNAME")
    password = os.getenv("SEED_ADMIN_PASSWORD")

    assert username
    assert password

    response = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )

    assert response.status_code == 200
    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_test_record(
    client: TestClient,
    auth_headers: dict[str, str],
) -> dict:
    unique = uuid4().hex[:8]

    response = client.post(
        "/records",
        headers=auth_headers,
        json={
            "title": f"Laptop {unique}",
            "description": "New laptop required",
            "category": "hardware",
        },
    )

    assert response.status_code == 201
    return response.json()


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_record(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    assert record["id"] > 0
    assert record["status"] == "new"
    assert record["title"].startswith("Laptop ")
    assert record["owner"] == os.getenv("SEED_ADMIN_USERNAME", "").lower()
    assert datetime.fromisoformat(record["created_at"]).tzinfo is not None


def test_create_record_trims_whitespace(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.post(
        "/records",
        headers=auth_headers,
        json={
            "title": "  Laptop Request  ",
            "category": "hardware",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Laptop Request"
    assert response.json()["owner"] == os.getenv("SEED_ADMIN_USERNAME", "").lower()


def test_create_record_invalid_title(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.post(
        "/records",
        headers=auth_headers,
        json={
            "title": "AB",
            "category": "hardware",
        },
    )
    assert response.status_code == 422


def test_create_record_unknown_field(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.post(
        "/records",
        headers=auth_headers,
        json={
            "title": "Laptop Request",
            "category": "hardware",
            "extra": "not allowed",
        },
    )
    assert response.status_code == 422


def test_create_record_owner_field_rejected(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.post(
        "/records",
        headers=auth_headers,
        json={
            "title": "Laptop Request",
            "category": "hardware",
            "owner": "someone-else",
        },
    )
    assert response.status_code == 422


def test_list_records(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.get(
        "/records",
        headers=auth_headers,
        params={"q": record["title"]},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert any(item["id"] == record["id"] for item in data["items"])


def test_get_record(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.get(
        f"/records/{record['id']}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == record["id"]


def test_get_missing_record(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.get("/records/999999999", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_patch_record(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.patch(
        f"/records/{record['id']}",
        headers=auth_headers,
        json={"title": "Updated Laptop Request"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Laptop Request"


def test_empty_patch(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.patch(
        f"/records/{record['id']}",
        headers=auth_headers,
        json={},
    )
    assert response.status_code == 422


def test_transition_record(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.post(
        f"/records/{record['id']}/transition",
        headers=auth_headers,
        json={"status": "in_review"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_review"


def test_illegal_transition(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.post(
        f"/records/{record['id']}/transition",
        headers=auth_headers,
        json={"status": "fulfilled"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "illegal_transition"


def test_unknown_path(client: TestClient) -> None:
    response = client.get("/unknown")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_method_not_allowed(client: TestClient) -> None:
    response = client.post("/health")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_patch_null_value(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    record = create_test_record(client, auth_headers)

    response = client.patch(
        f"/records/{record['id']}",
        headers=auth_headers,
        json={"title": None},
    )
    assert response.status_code == 422

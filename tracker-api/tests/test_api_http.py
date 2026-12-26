
import uuid
from collections.abc import Iterator
from datetime import datetime

import httpx
import pytest

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def client() -> Iterator[httpx.Client]:
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as http:
        yield http


def unique_record(client: httpx.Client) -> dict:
    unique = uuid.uuid4().hex[:8]

    response = client.post(
        "/records",
        json={
            "title": f"Laptop {unique}",
            "description": f"Request {unique}",
            "owner": "Deepika",
            "category": "hardware",
        },
    )

    assert response.status_code == 201
    return response.json()


def check_error(response: httpx.Response, expected_status: int) -> None:
    assert response.status_code == expected_status

    body = response.json()

    assert "error" in body
    assert "code" in body["error"]
    assert "message" in body["error"]
    assert "details" in body["error"]


def test_http_health(client: httpx.Client) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    ("length", "expected_status"),
    [
        (2, 422),
        (3, 201),
        (120, 201),
        (121, 422),
    ],
)
def test_title_length_boundaries(
    client: httpx.Client,
    length: int,
    expected_status: int,
) -> None:
    response = client.post(
        "/records",
        json={
            "title": "A" * length,
            "owner": "Deepika",
            "category": "hardware",
        },
    )

    if expected_status == 422:
        check_error(response, 422)
    else:
        assert response.status_code == 201


@pytest.mark.parametrize(
    ("limit", "expected_status"),
    [
        (0, 422),
        (1, 200),
        (100, 200),
        (101, 422),
    ],
)
def test_limit_boundaries(
    client: httpx.Client,
    limit: int,
    expected_status: int,
) -> None:
    response = client.get(
        "/records",
        params={"limit": limit},
    )

    if expected_status == 422:
        check_error(response, 422)
    else:
        assert response.status_code == 200
        assert response.json()["limit"] == limit


def test_http_create_record(client: httpx.Client) -> None:
    record = unique_record(client)

    assert record["id"] > 0
    assert record["status"] == "new"
    assert datetime.fromisoformat(record["created_at"]).tzinfo is not None


def test_http_read_record(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.get(f"/records/{record['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == record["id"]


def test_http_list_records(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.get(
        "/records",
        params={"q": record["title"]},
    )

    assert response.status_code == 200

    body = response.json()

    assert isinstance(body["items"], list)
    assert body["total"] >= 1
    assert body["limit"] == 20
    assert body["offset"] == 0


def test_http_patch_record(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.patch(
        f"/records/{record['id']}",
        json={"title": "Updated Laptop Request"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Laptop Request"


def test_http_empty_patch(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.patch(
        f"/records/{record['id']}",
        json={},
    )

    check_error(response, 422)


def test_http_legal_transition(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.post(
        f"/records/{record['id']}/transition",
        json={"status": "in_review"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_review"


def test_http_illegal_transition(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.post(
        f"/records/{record['id']}/transition",
        json={"status": "fulfilled"},
    )

    check_error(response, 409)
    assert response.json()["error"]["code"] == "illegal_transition"


def test_http_missing_record(client: httpx.Client) -> None:
    response = client.get("/records/999999999")

    check_error(response, 404)
    assert response.json()["error"]["code"] == "not_found"


def test_http_invalid_json(client: httpx.Client) -> None:
    response = client.post(
        "/records",
        content="this is not valid JSON",
        headers={"Content-Type": "application/json"},
    )

    check_error(response, 400)


def test_http_unknown_path(client: httpx.Client) -> None:
    response = client.get("/unknown-day-six-path")

    check_error(response, 404)


def test_http_method_not_allowed(client: httpx.Client) -> None:
    response = client.post("/health")

    check_error(response, 405)
    assert response.json()["error"]["code"] == "method_not_allowed"

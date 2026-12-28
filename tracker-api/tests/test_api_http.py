
import os
import uuid
from collections.abc import Iterator
from datetime import datetime

import httpx
import pytest
from dotenv import load_dotenv

BASE_URL = "http://127.0.0.1:8000"
TEST_PASSWORD = "TestPassword@123"


@pytest.fixture
def client() -> Iterator[httpx.Client]:
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as http:
        username = f"requester_{uuid.uuid4().hex[:10]}"

        register = http.post(
            "/auth/register",
            json={
                "username": username,
                "password": TEST_PASSWORD,
            },
        )
        assert register.status_code == 201, register.text

        login = http.post(
            "/auth/login",
            json={
                "username": username,
                "password": TEST_PASSWORD,
            },
        )
        assert login.status_code == 200, login.text

        token = login.json()["access_token"]
        http.headers["Authorization"] = f"Bearer {token}"

        yield http


@pytest.fixture
def admin_headers() -> dict[str, str]:
    load_dotenv()

    username = os.getenv("SEED_ADMIN_USERNAME")
    password = os.getenv("SEED_ADMIN_PASSWORD")

    assert username, "SEED_ADMIN_USERNAME is missing from .env"
    assert password, "SEED_ADMIN_PASSWORD is missing from .env"

    with httpx.Client(base_url=BASE_URL, timeout=10.0) as http:
        response = http.post(
            "/auth/login",
            json={
                "username": username,
                "password": password,
            },
        )

        assert response.status_code == 200, response.text

        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}


def unique_record(client: httpx.Client) -> dict:
    unique = uuid.uuid4().hex[:8]

    response = client.post(
        "/records",
        json={
            "title": f"Laptop {unique}",
            "description": f"Request {unique}",
            "category": "hardware",
        },
    )

    assert response.status_code == 201, response.text
    return response.json()


def check_error(response: httpx.Response, expected_status: int) -> None:
    assert response.status_code == expected_status, response.text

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
            "category": "hardware",
        },
    )

    if expected_status == 422:
        check_error(response, 422)
    else:
        assert response.status_code == 201, response.text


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


def test_http_patch_record(
    client: httpx.Client,
    admin_headers: dict[str, str],
) -> None:
    record = unique_record(client)

    response = client.patch(
        f"/records/{record['id']}",
        json={"title": "Updated Laptop Request"},
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text
    assert response.json()["title"] == "Updated Laptop Request"


def test_http_empty_patch(
    client: httpx.Client,
    admin_headers: dict[str, str],
) -> None:
    record = unique_record(client)

    response = client.patch(
        f"/records/{record['id']}",
        json={},
        headers=admin_headers,
    )

    check_error(response, 422)


def test_http_legal_transition(client: httpx.Client) -> None:
    record = unique_record(client)

    response = client.post(
        f"/records/{record['id']}/transition",
        json={"status": "in_review"},
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "in_review"


def test_http_illegal_transition(
    client: httpx.Client,
    admin_headers: dict[str, str],
) -> None:
    record = unique_record(client)

    response = client.post(
        f"/records/{record['id']}/transition",
        json={"status": "fulfilled"},
        headers=admin_headers,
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

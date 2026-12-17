"""Test observation update endpoints"""

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)

OBSERVATION_ENDPOINTS = [
    (
        "/internal/update-out-of-date-connectivity-observations",
        "update-out-of-date-connectivity-observations",
    ),
    (
        "/internal/update-out-of-date-log-first-observations",
        "update-out-of-date-log-first-observations",
    ),
    (
        "/internal/update-out-of-date-log-last-observations",
        "update-out-of-date-log-last-observations",
    ),
    (
        "/internal/update-out-of-date-recent-changes-observations",
        "update-out-of-date-recent-changes-observations",
    ),
    (
        "/internal/update-out-of-date-property-observations",
        "update-out-of-date-property-observations",
    ),
    (
        "/internal/update-out-of-date-quantity-observations",
        "update-out-of-date-quantity-observations",
    ),
    (
        "/internal/update-out-of-date-software-observations",
        "update-out-of-date-software-observations",
    ),
    (
        "/internal/update-out-of-date-stats-observations",
        "update-out-of-date-stats-observations",
    ),
    (
        "/internal/update-out-of-date-time-to-first-value-observations",
        "update-out-of-date-time-to-first-value-observations",
    ),
    (
        "/internal/update-out-of-date-user-observations",
        "update-out-of-date-user-observations",
    ),
    (
        "/internal/update-out-of-date-external-identifier-observations",
        "update-out-of-date-external-identifier-observations",
    ),
]


@pytest.mark.parametrize(
    ("endpoint", "function_name"),
    OBSERVATION_ENDPOINTS,
)
def test_observation_update_endpoint(endpoint, function_name, monkeypatch):
    """Test an observation update endpoint returns its task result."""
    monkeypatch.setenv("SCHEDULER_TOKEN", "test-token")

    result = SimpleNamespace(success=3, failure=1, total=4)

    with patch(
        f"fetch_data.{function_name}",
        new_callable=AsyncMock,
    ) as mock_update:
        mock_update.return_value = result

        response = client.post(
            endpoint,
            headers={"X-Scheduler-Token": "test-token"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "success": 3,
        "failure": 1,
        "total": 4,
    }
    mock_update.assert_awaited_once()


@pytest.mark.parametrize(
    "endpoint",
    [endpoint for endpoint, _ in OBSERVATION_ENDPOINTS],
)
def test_observation_update_endpoint_rejects_invalid_token(endpoint, monkeypatch):
    """Test observation update endpoints reject invalid scheduler tokens."""
    monkeypatch.setenv("SCHEDULER_TOKEN", "correct-token")

    response = client.post(
        endpoint,
        headers={"X-Scheduler-Token": "invalid-token"},
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Forbidden"}

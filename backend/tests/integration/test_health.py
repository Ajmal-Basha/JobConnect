
"""
JobConnect - Health Endpoint Integration Tests

Purpose:
    Verify that the application health endpoint works correctly.
"""


def test_health_check(client):
    """
    Verify that the API health endpoint returns HTTP 200.
    """

    response = client.get("/health")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["status"] == "healthy"
    assert "message" in response_data


def test_health_check_response_structure(client):
    """
    Verify the structure of the health endpoint response.
    """

    response = client.get("/health")

    assert response.status_code == 200
    assert set(response.json().keys()) == {
        "status",
        "message",
    }

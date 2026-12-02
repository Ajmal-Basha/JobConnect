
"""
JobConnect - API Version Integration Tests

Purpose:
    Verify the availability and response structure of API v1.
"""


def test_api_v1_endpoint(client):
    """
    Verify that the versioned API endpoint is accessible.
    """

    response = client.get("/api/v1/")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["success"] is True
    assert response_data["version"] == "v1"
    assert response_data["status"] == "active"


def test_api_v1_response_structure(client):
    """
    Verify the versioned API response structure.
    """

    response = client.get("/api/v1/")

    assert response.status_code == 200

    assert set(response.json().keys()) == {
        "success",
        "message",
        "version",
        "status",
    }

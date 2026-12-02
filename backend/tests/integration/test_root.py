
"""
JobConnect - Root Endpoint Integration Tests

Purpose:
    Verify the root endpoint response and application information.
"""


def test_root_endpoint(client):
    """
    Verify that the root endpoint returns HTTP 200.
    """

    response = client.get("/")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["status"] == "success"
    assert response_data["application"] == "JobConnect"


def test_root_endpoint_response_structure(client):
    """
    Verify the root endpoint response structure.
    """

    response = client.get("/")

    assert response.status_code == 200

    assert set(response.json().keys()) == {
        "message",
        "status",
        "application",
    }


"""
JobConnect - CORS Integration Tests

Purpose:
    Verify Cross-Origin Resource Sharing configuration.
"""


def test_cors_allows_approved_frontend_origin(client):
    """
    Verify that the configured frontend origin is permitted.
    """

    response = client.options(
        "/api/v1/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200

    assert (
        response.headers.get("access-control-allow-origin")
        == "http://localhost:5173"
    )

    assert (
        response.headers.get("access-control-allow-credentials")
        == "true"
    )


def test_cors_rejects_unapproved_origin(client):
    """
    Verify that an unapproved origin does not receive CORS permission.
    """

    response = client.options(
        "/api/v1/",
        headers={
            "Origin": "http://malicious.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400

    assert (
        response.headers.get("access-control-allow-origin")
        is None
    )

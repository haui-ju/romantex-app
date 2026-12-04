from .conftest import ALLOWED_ORIGIN


def test_allowed_origin_gets_cors_header(client):
    response = client.get("/health", headers={"Origin": ALLOWED_ORIGIN})
    assert response.headers["access-control-allow-origin"] == ALLOWED_ORIGIN


def test_other_origin_gets_no_cors_header(client):
    response = client.get("/health", headers={"Origin": "http://ajeno.example"})
    assert "access-control-allow-origin" not in response.headers


def test_docs_is_scalar_and_lists_the_endpoints(client):
    page = client.get("/docs")
    assert page.status_code == 200
    assert "scalar" in page.text.lower()
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/health", "/chat", "/conversations/{conversation_id}/messages"} <= set(paths)
    assert "/docs" not in paths


def test_swagger_and_redoc_are_off(client):
    assert client.get("/redoc").status_code == 404
    assert client.get("/docs/oauth2-redirect").status_code == 404

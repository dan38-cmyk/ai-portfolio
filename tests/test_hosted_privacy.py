"""Production-only protections with temporary local data."""

from dataclasses import replace

from fastapi.testclient import TestClient

from app.main import create_app


def test_hosted_portfolio(settings):
    """Keep public content and existing login while limiting assistant requests."""
    origin = "https://portfolio.example"
    app = create_app(replace(settings, origin=origin, mode="production"))
    with TestClient(app, base_url=origin) as browser:
        assert browser.get("/").headers["permissions-policy"]
        login = browser.get("/login")
        assert login.status_code == 200 and "/signup" not in login.text
        for path in ("/signup", "/api/signup", "/docs", "/openapi.json"):
            assert browser.get(path).status_code == 404
        for path in ("/signup", "/api/signup"):
            assert browser.post(path).status_code == 404
        endpoint = "/api/portfolio-question"
        prompt = {"question": "May I get a resume?"}
        assert browser.post(endpoint, json=prompt).status_code == 403
        browser.headers["origin"] = origin
        assert browser.post(endpoint, content="hello").status_code == 415
        assert browser.post(endpoint, json={"question": "a" * 5000}).status_code == 413
        for _ in range(5):
            result = browser.post(endpoint, json=prompt).json()
            assert result["status"] == "contact" and "question" not in result
        assert browser.post(endpoint, json=prompt).status_code == 429

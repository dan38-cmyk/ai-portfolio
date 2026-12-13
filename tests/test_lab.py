"""Engineering lab coverage including origin boundaries."""

from app.features import lab


def test_lab_pages(client, monkeypatch, tmp_path):
    """Every navigation link resolves and the external feed can be offline."""
    monkeypatch.setattr(lab, "CACHE", tmp_path / "missing.json")
    for slug in lab.PAGES:
        response = client.get("/lab/" + slug)
        assert response.status_code == 200
        assert 'aria-current="page"' in response.text
        assert "connect-src 'self'" in response.headers["content-security-policy"]
    assert client.get("/lab/unknown").status_code == 404
    assert "Waiting for a public" in client.get("/lab/activity").text
    assert "Overstated" in client.get("/lab/evaluation").text


def test_cache_public_assets_only(client):
    """Keep page responses private. Allow reuse of public assets."""
    assert client.get("/").headers["cache-control"] == "no-store"
    asset = client.get("/static/inventory.js", headers={"Accept-Encoding": "gzip"})
    assert asset.headers["content-encoding"] == "gzip"
    assert "max-age" in asset.headers["cache-control"]
    for img in ("recovery", "inventory"):
        preview = client.get("/static/" + img + "-preview.jpg")
        assert preview.status_code == 200 and len(preview.content) < 150000

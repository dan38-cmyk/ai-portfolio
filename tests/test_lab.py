"""Keep the public project collection limited to coursework."""

from app.features import lab


def test_school_projects_only(client):
    """Retired demonstrations and personal case studies have no public pages."""
    projects = client.get("/projects").text
    assert "Personal" not in projects
    assert "Full-Stack Task Manager" not in projects
    assert "Running a public AI portfolio" not in projects
    for url in ("/lab", "/projects/task-manager", "/projects/operations"):
        assert client.get(url).status_code == 404
    for slug in lab.PAGES:
        assert client.get("/lab/" + slug).status_code == 404


def test_cache_public_assets_only(client):
    """Keep page responses private. Allow reuse of public assets."""
    assert client.get("/").headers["cache-control"] == "no-store"
    asset = client.get("/static/inventory.js", headers={"Accept-Encoding": "gzip"})
    assert asset.headers["content-encoding"] == "gzip"
    assert "max-age" in asset.headers["cache-control"]
    for img in ("recovery", "inventory"):
        preview = client.get("/static/" + img + "-preview.jpg")
        assert preview.status_code == 200 and len(preview.content) < 150000

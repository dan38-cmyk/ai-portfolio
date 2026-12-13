"""Checks for the portfolio case studies and their evidence links."""


def test_project_case_studies_link_to_evidence(client):
    page = client.get("/")
    assert page.status_code == 200
    assert 'id="individual-case-study"' in page.text
    assert 'id="group-case-study"' in page.text
    assert (
        "https://github.com/dan38-cmyk/RAG-Research/"
        "blob/main/evidence/hosted-check-1.json" in page.text
    )
    assert "https://github.com/mtm5913/lecture-to-learning" in page.text
    assert 'href="http://' not in page.text
    assert "Aug 2020" in page.text


def test_direct_project_articles_have_source_demo_and_code_links(client):
    """Final submission links lead to separate articles, including group evidence."""
    hub = client.get("/projects")
    assert hub.status_code == 200
    for slug in ("portfolio", "northline", "sql-assistant", "lecture-to-learning"):
        assert f'href="/projects/{slug}"' in hub.text
        article = client.get(f"/projects/{slug}")
        assert article.status_code == 200
        assert "<article" in article.text
        assert "https://github.com/" in article.text
        assert 'href="/projects"' in article.text
    group = client.get("/projects/lecture-to-learning").text
    assert "https://lecture.megan373lab.xyz/" in group
    assert "docs/VECTOR-RAG.md" in group
    assert "synthetic" in group
    assert "vector retrieval" in group.lower()
    assert "does not guarantee" in group.lower()
    assert client.get("/projects/unknown-article").status_code == 404

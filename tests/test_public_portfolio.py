"""Public portfolio navigation, citations and contact privacy."""

import re

import pytest

from app import portfolio_bot


def test_resume_requests_go_to_linkedin(client):
    """Keep personal files and direct contact links off public pages."""
    home = client.get("/").text
    assert re.search(r'href="https://linkedin.com/in/[^"]+">Request resume', home)
    assert not re.search(r"mailto:|tel:|\.(?:pdf|docx?)", home, re.I)
    for slug in ("vibeshift", "task-manager", "safety-locator"):
        assert f'href="/projects/{slug}"' in client.get("/projects").text
        article = client.get(f"/projects/{slug}")
        assert article.status_code == 200
        assert 'class="steps"' in article.text


@pytest.mark.parametrize(
    "question",
    [
        "Can I get a résumé?",
        "His email?",
        "Phone number?",
        "Home address?",
        "Call 202-555-0100",
        "Email me at test@example.org",
    ],
)
def test_contact_never_calls_provider(client, monkeypatch, question):
    """Handle contact locally without echoing the visitor's message."""

    def unexpected_call():
        pytest.fail("A contact request reached the retrieval step")

    monkeypatch.setattr(portfolio_bot, "import_source", unexpected_call)
    reply = client.post("/api/portfolio-question", json={"question": question}).json()
    assert reply["status"] == "contact"
    assert question not in str(reply)
    assert reply["retrieved_chunks"] == []


def test_citations_lead_to_public_evidence(client, tmp_path, monkeypatch):
    """Use only temporary retrieval data and no model calls."""
    monkeypatch.setattr(portfolio_bot, "RUNTIME", tmp_path)
    reply = portfolio_bot.ask("VibeShift clustering and recovery", use_model=False)
    assert reply["retrieved_chunks"][0]["source_url"] == "/projects/vibeshift"
    for source in reply["sources"]:
        assert client.get(source["url"]).status_code == 200
    with portfolio_bot.database() as connection:
        for passage in connection.execute("SELECT text FROM chunks"):
            assert not re.search(r"@|\b\d{3}[-. ]\d{3}[-. ]\d{4}\b", passage["text"])


def test_suppress_model_contact_details(tmp_path, monkeypatch):
    """Do not display fabricated contact details even with a valid citation."""
    monkeypatch.setattr(portfolio_bot, "RUNTIME", tmp_path)
    monkeypatch.setattr(
        portfolio_bot,
        "generate",
        lambda _, chunks: {
            "status": "generated",
            "answer": "test@example.org [" + chunks[0]["id"] + "]",
        },
    )
    reply = portfolio_bot.ask("VibeShift")
    assert reply["status"] == "contact"
    assert "example.org" not in str(reply)

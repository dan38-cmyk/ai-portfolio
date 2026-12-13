"""Public service history and course summaries."""

from app.features import availability
from app import portfolio_bot


def test_no_unobserved_uptime(client, monkeypatch, tmp_path):
    """Never report historical coverage without samples."""
    monkeypatch.setattr(availability, "DATA", tmp_path / "missing")
    assert "Waiting for the first check" in client.get("/status").text
    readings = [[100, 20, None, 30], [200, 10, 11, 12]]
    report = availability.summary(readings, 201)
    assert report["services"][1]["rate"] == "50.00%"
    assert availability.summary(readings, 1500)["state"] == "Checks overdue"
    assert "/projects/operations" not in client.get("/status").text


def test_course_updates(client, monkeypatch, tmp_path):
    """Keep school project descriptions, without duplicate hero links."""
    page = client.get("/").text
    assert "ESP32" not in page
    assert "Projects from 13 NJIT courses" in page
    hero = page.split('class="hero"', 1)[1].split("</section>", 1)[0]
    assert "<a " not in hero
    for title in (
        "Cars To Go",
        "VibeShift",
        "Roll a Ball",
        "3Designtional",
        "Safety Locator",
        "Lecture to Learning",
        "Internet voting debate",
        "NVIDIA social media analysis",
        "Portfolio wireframes",
        "Packet Tracer and Wireshark",
        "Wireless design for four offices",
        "Restaurant allergy research",
        "Ownership and access in emerging technology",
    ):
        assert title in page
    monkeypatch.setattr(portfolio_bot, "RUNTIME", tmp_path)
    result = portfolio_bot.ask("IT202 Cars To Go", use_model=False)
    assert "Cars To Go" in result["retrieved_chunks"][0]["text"]

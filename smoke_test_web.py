#!/usr/bin/env python3
"""Tiny smoke test for the Flask web UI."""

from pathlib import Path

from web_app import create_app, linkify_jira_text, load_jira_links


app = create_app()

jira_links = load_jira_links(Path(__file__).resolve().parent / "jira_links.json")
linked = str(linkify_jira_text("Fix FID2402-4248 and CMSEVO1-8667", jira_links))
assert "https://jira.skoda.vwgroup.com/browse/FID2402-4248" in linked, "Expected FID2402 link not found"
assert "https://jira.ard.de/browse/CMSEVO1-8667" in linked, "Expected CMSEVO1 link not found"

template_linked = str(linkify_jira_text("Investigate CMSEVO1-9999", jira_links))
assert "https://jira.ard.de/browse/CMSEVO1-9999" in template_linked, "Expected template-based link not found"


with app.test_client() as client:
    response = client.get("/?days=7")
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"
    body = response.data.decode("utf-8")
    assert "Git History Analyzer" in body, "Expected page title not found"
    assert "total commits" in body, "Expected report stats not found"

print("Web UI smoke test passed")




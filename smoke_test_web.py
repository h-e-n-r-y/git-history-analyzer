#!/usr/bin/env python3
"""Tiny smoke test for the Flask web UI."""

from pathlib import Path

from web_app import create_app


app = create_app()


with app.test_client() as client:
    response = client.get("/?days=7")
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"
    body = response.data.decode("utf-8")
    assert "Git History Analyzer" in body, "Expected page title not found"
    assert "total commits" in body, "Expected report stats not found"

print("Web UI smoke test passed")




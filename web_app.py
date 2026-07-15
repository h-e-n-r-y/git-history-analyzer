#!/usr/bin/env python3
"""Flask web UI for Git History Analyzer."""

from datetime import datetime
import json
from pathlib import Path
import re

from flask import Flask, render_template, request
from markupsafe import Markup, escape

from git_history_analyzer import GitHistoryAnalyzer


def load_jira_links(config_path):
    """Load JIRA mapping config from JSON.

    Supports either:
    - Legacy flat mapping: {"PROJ-1": "https://.../PROJ-1"}
    - Structured mapping: {"exact": {...}, "project_templates": {"PROJ": "https://.../{id}"}}
    """
    path = Path(config_path)
    if not path.exists():
        return {}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}

    if not isinstance(data, dict):
        return {"exact": {}, "project_templates": {}}

    # Backward compatibility: treat flat string->string as exact mapping.
    if all(isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
        return {"exact": {str(k): str(v) for k, v in data.items()}, "project_templates": {}}

    exact_raw = data.get("exact", {})
    templates_raw = data.get("project_templates", {})

    exact = {}
    if isinstance(exact_raw, dict):
        exact = {str(k): str(v) for k, v in exact_raw.items() if isinstance(k, str) and isinstance(v, str)}

    project_templates = {}
    if isinstance(templates_raw, dict):
        project_templates = {
            str(k): str(v)
            for k, v in templates_raw.items()
            if isinstance(k, str) and isinstance(v, str)
        }

    return {"exact": exact, "project_templates": project_templates}


def build_jira_regex(jira_links):
    """Build a regex that matches configured JIRA IDs and project-key patterns."""
    exact = jira_links.get("exact", {})
    project_templates = jira_links.get("project_templates", {})
    if not exact and not project_templates:
        return None

    patterns = []
    if exact:
        exact_pattern = "|".join(re.escape(key) for key in sorted(exact.keys(), key=len, reverse=True))
        patterns.append(f"(?:{exact_pattern})")

    if project_templates:
        key_pattern = "|".join(re.escape(key) for key in sorted(project_templates.keys(), key=len, reverse=True))
        patterns.append(rf"(?:{key_pattern})-\d+")

    return re.compile(rf"\b(?:{'|'.join(patterns)})\b")


def resolve_jira_url(issue_id, jira_links):
    """Resolve issue ID to URL via exact mapping first, then project template."""
    exact = jira_links.get("exact", {})
    project_templates = jira_links.get("project_templates", {})

    if issue_id in exact:
        return exact[issue_id]

    project_key = issue_id.split("-", 1)[0]
    template = project_templates.get(project_key)
    if template:
        return template.replace("{id}", issue_id)
    return None


def linkify_jira_text(text, jira_links, jira_regex=None):
    """Replace configured JIRA IDs in text with clickable links."""
    if not text:
        return Markup("")

    jira_regex = jira_regex or build_jira_regex(jira_links)
    if jira_regex is None:
        return escape(text)

    result = Markup("")
    last_idx = 0
    for match in jira_regex.finditer(text):
        start, end = match.span()
        issue_id = match.group(0)
        result += escape(text[last_idx:start])
        url = resolve_jira_url(issue_id, jira_links)
        if url:
            safe_url = escape(url)
            safe_issue_id = escape(issue_id)
            result += Markup(
                f'<a class="jira-link" href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_issue_id}</a>'
            )
        else:
            result += escape(issue_id)
        last_idx = end

    result += escape(text[last_idx:])
    return result


def create_app():
    app = Flask(__name__)
    jira_links = load_jira_links(Path(__file__).resolve().parent / "jira_links.json")
    jira_regex = build_jira_regex(jira_links)

    @app.template_filter("linkify_jira")
    def linkify_jira(value):
        return linkify_jira_text(value, jira_links, jira_regex)

    @app.get("/")
    def index():
        days_raw = request.args.get("days", "7")
        try:
            days = int(days_raw)
        except ValueError:
            days = 7
        days = max(1, min(days, 3650))

        analyzer = GitHistoryAnalyzer(days=days, git_base_path="~/git", verbose=False)
        found = analyzer.find_repositories()
        if found:
            analyzer.get_commits()

        report = analyzer.build_report_data()
        generated_at = datetime.fromisoformat(report["generated"]).strftime("%Y-%m-%d %H:%M:%S")

        repositories = []
        for repo_name, repo_data in report["repositories"].items():
            repositories.append(
                {
                    "name": repo_name,
                    "commit_count": repo_data["commit_count"],
                    "commits": repo_data["commits"],
                }
            )

        return render_template(
            "index.html",
            days=days,
            base_path=str(Path("~/git").expanduser()),
            generated_at=generated_at,
            author=report["author"],
            total_commits=report["total_commits"],
            repos_with_commits=len(repositories),
            total_repos_scanned=len(analyzer.repos),
            jira_mappings_count=(
                len(jira_links.get("exact", {})) + len(jira_links.get("project_templates", {}))
            ),
            repositories=repositories,
        )

    return app


app = create_app()


if __name__ == "__main__":
    # Debug mode is enabled for local development convenience.
    app.run(host="127.0.0.1", port=5000, debug=True)




#!/usr/bin/env python3
"""Flask web UI for Git History Analyzer."""

from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request

from git_history_analyzer import GitHistoryAnalyzer


def create_app():
    app = Flask(__name__)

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
            repositories=repositories,
        )

    return app


app = create_app()


if __name__ == "__main__":
    # Debug mode is enabled for local development convenience.
    app.run(host="127.0.0.1", port=5000, debug=True)


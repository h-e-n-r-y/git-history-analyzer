#!/usr/bin/env python3
"""
Git History Analyzer - Analyzes git history across all repos under ~/git
and generates a report of commits from the current user.
"""

import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
import json


class GitHistoryAnalyzer:
    def __init__(self, days=7, git_base_path=None, verbose=True):
        """
        Initialize the analyzer.

        Args:
            days: Number of days to look back (default 7)
            git_base_path: Base path to search for repos (default ~/git)
        """
        self.days = days
        self.git_base_path = Path(git_base_path or "~/git").expanduser()
        self.verbose = verbose
        self.user_name = self._get_git_user_name()
        self.user_email = self._get_git_user_email()
        self.repos = []
        self.commits = defaultdict(list)

    def _log(self, message):
        """Print only when verbose mode is enabled."""
        if self.verbose:
            print(message)

    def _get_git_user_name(self):
        """Get the current git user name."""
        try:
            result = subprocess.run(
                ["git", "config", "--global", "user.name"],
                capture_output=True,
                text=True,
                check=False
            )
            return result.stdout.strip()
        except Exception as e:
            print(f"Warning: Could not get git user name: {e}")
            return None

    def _get_git_user_email(self):
        """Get the current git user email."""
        try:
            result = subprocess.run(
                ["git", "config", "--global", "user.email"],
                capture_output=True,
                text=True,
                check=False
            )
            return result.stdout.strip()
        except Exception as e:
            print(f"Warning: Could not get git user email: {e}")
            return None

    def find_repositories(self):
        """Find all git repositories under the base path (recursive)."""
        self._log(f"Searching for git repositories under {self.git_base_path}...")

        def search_recursive(path, depth=0):
            """Recursively search for git repositories."""
            try:
                for item in path.iterdir():
                    if item.is_dir() and not item.name.startswith('.'):
                        git_dir = item / ".git"
                        if git_dir.exists():
                            self.repos.append(item)
                            indent = "  " * (depth + 1)
                            self._log(f"{indent}Found: {'/'.join(item.relative_to(self.git_base_path).parts)}")
                        else:
                            # Recursively search subdirectories
                            search_recursive(item, depth + 1)
            except PermissionError:
                # Skip directories we don't have permission to access
                pass

        search_recursive(self.git_base_path)

        if not self.repos:
            self._log("No git repositories found!")
            return False

        self._log(f"\nTotal repositories found: {len(self.repos)}\n")
        return True

    def _parse_commit(self, line):
        """Parse a single commit log line."""
        parts = line.split("|", 4)
        if len(parts) == 5:
            return {
                "hash": parts[0].strip(),
                "author": parts[1].strip(),
                "date": parts[2].strip(),
                "subject": parts[3].strip(),
                "body": parts[4].strip()
            }
        return None

    def get_commits(self):
        """Get commits from all repos for the specified number of days."""
        cutoff_date = datetime.now() - timedelta(days=self.days)
        cutoff_str = cutoff_date.strftime("%Y-%m-%d")

        self._log(f"Analyzing commits from the last {self.days} days (since {cutoff_str})...")
        self._log(f"Looking for commits from: {self.user_name or self.user_email}\n")

        for repo in self.repos:
            try:
                # Format: hash|author|date|subject|body
                format_str = "%H|%an|%ai|%s|%b"

                result = subprocess.run(
                    [
                        "git",
                        "-C", str(repo),
                        "log",
                        f"--since={cutoff_str}",
                        f"--format={format_str}",
                        "--author=" + (self.user_name if self.user_name else self.user_email or "")
                    ],
                    capture_output=True,
                    text=True,
                    check=False
                )

                if result.stdout.strip():
                    commits = []
                    for line in result.stdout.strip().split("\n"):
                        if line:
                            commit = self._parse_commit(line)
                            if commit:
                                commits.append(commit)

                    if commits:
                        repo_key = str(repo.relative_to(self.git_base_path))
                        self.commits[repo_key] = commits
                        self._log(f"  {repo_key}: {len(commits)} commits")

            except Exception as e:
                self._log(f"  Error processing {repo}: {e}")

    def build_report_data(self):
        """Build a structured report payload suitable for CLI and web output."""
        return {
            "generated": datetime.now().isoformat(),
            "analysis_period_days": self.days,
            "author": self.user_name or self.user_email or "Unknown",
            "total_commits": sum(len(commits) for commits in self.commits.values()),
            "repositories": {
                repo_name: {
                    "commit_count": len(self.commits[repo_name]),
                    "commits": self.commits[repo_name],
                }
                for repo_name in sorted(self.commits.keys())
            },
        }

    def generate_report(self, output_file=None):
        """Generate a text report of the analyzed commits."""
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("GIT HISTORY ANALYSIS REPORT")
        report_lines.append("=" * 80)
        report_lines.append("")
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Analysis Period: Last {self.days} days")
        report_lines.append(f"Author: {self.user_name or self.user_email or 'Unknown'}")
        report_lines.append("")

        total_commits = sum(len(commits) for commits in self.commits.values())
        report_lines.append(f"Total Commits: {total_commits}")
        report_lines.append(f"Repositories with Commits: {len(self.commits)}")
        report_lines.append("")

        if not self.commits:
            report_lines.append("No commits found for the specified period.")
        else:
            report_lines.append("-" * 80)

            for repo_name in sorted(self.commits.keys()):
                commits = self.commits[repo_name]
                report_lines.append(f"\nRepository: {repo_name}")
                report_lines.append(f"Commits: {len(commits)}")
                report_lines.append("-" * 80)

                for commit in reversed(commits):  # Most recent last
                    report_lines.append(f"\nCommit: {commit['hash'][:7]}")
                    report_lines.append(f"Date:   {commit['date']}")
                    report_lines.append(f"Author: {commit['author']}")
                    report_lines.append(f"Subject: {commit['subject']}")
                    if commit['body']:
                        report_lines.append(f"Body:\n{commit['body']}")

        report_lines.append("")
        report_lines.append("=" * 80)

        report_text = "\n".join(report_lines)

        # Print to console
        self._log("\n" + report_text)

        # Save to file if specified
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(report_text)
            self._log(f"\nReport saved to: {output_file}")

        return report_text

    def generate_json_report(self, output_file=None):
        """Generate a JSON report of the analyzed commits."""
        report_data = self.build_report_data()

        json_text = json.dumps(report_data, indent=2)

        # Save to file if specified
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(json_text)
            self._log(f"JSON report saved to: {output_file}")

        return json_text

    def run(self, output_file=None, json_file=None):
        """Run the complete analysis."""
        if not self.find_repositories():
            return False

        self.get_commits()
        self.generate_report(output_file)

        if json_file:
            self.generate_json_report(json_file)

        return True


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Analyze git history across repositories under ~/git"
    )
    parser.add_argument(
        "-d", "--days",
        type=int,
        default=7,
        help="Number of days to look back (default: 7)"
    )
    parser.add_argument(
        "-p", "--path",
        default="~/git",
        help="Base path to search for repositories (default: ~/git)"
    )
    parser.add_argument(
        "-o", "--output",
        help="Save text report to file"
    )
    parser.add_argument(
        "-j", "--json",
        help="Save JSON report to file"
    )

    args = parser.parse_args()

    analyzer = GitHistoryAnalyzer(days=args.days, git_base_path=args.path)
    analyzer.run(output_file=args.output, json_file=args.json)


if __name__ == "__main__":
    main()




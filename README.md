# Git History Analyzer

A Python utility to analyze git commit history across all repositories under `~/git` and generate detailed reports of commits from the current user.

## Features

- **Scans all git repositories** under `~/git` (or a custom path)
- **Filters commits by author** - Automatically uses your configured git user
- **Customizable time period** - Analyze the last n days (default: 7)
- **Web UI** - Select number of days from a form and view a styled report in the browser
- **JIRA auto-linking** - Configurable JIRA IDs are rendered as links in the web report
- **Multiple output formats**:
  - Text report (human-readable)
  - JSON report (machine-readable)
  - Console output (always displayed)
- **Easy-to-use command-line interface**

## Installation

The CLI script requires Python 3.6+ and git.

For the web UI, install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

### Option 1: Using the wrapper script directly

```bash
/Users/henry/git/git-history-analyzer/analyze-git-history [options]
```

### Option 2: Running the Python script directly

```bash
python3 /Users/henry/git/git-history-analyzer/git_history_analyzer.py [options]
```

### Option 3: Add to your PATH (recommended)

```bash
# Add this line to your ~/.config/fish/config.fish (or equivalent shell config)
set -gx PATH /Users/henry/git/git-history-analyzer $PATH

# Then you can run it from anywhere:
analyze-git-history [options]
```

## Usage

### Basic Usage

Analyze commits from the last 7 days (default):

```bash
python3 git_history_analyzer.py
```

### Web UI

Run the local web server:

```bash
python3 web_app.py
```

Or with the wrapper:

```bash
./run-web-ui
```

Then open `http://127.0.0.1:5000` and choose the number of days in the form.

### JIRA Link Configuration

The web UI reads JIRA mappings from `jira_links.json` and auto-links matching IDs in commit subject/body text.

Example:

```json
{
  "project_templates": {
    "PROJECT1": "https://jira.project1.de/browse/{id}",
    "PROJECT2": "https://jira.project2.com/browse/{id}",
    "THIRDPROJECT": "https://jira.example3.com/browse/{id}"
  }
}
```

`project_templates` auto-links all IDs for a project key (for example `PROJECT1-9999`).

You can add more project templates by editing `jira_links.json` and reloading the page.

Or using the wrapper:

```bash
./analyze-git-history
```

### Analyze Different Time Periods

Last 14 days:
```bash
python3 git_history_analyzer.py --days 14
```

Last 1 day:
```bash
python3 git_history_analyzer.py --days 1
```

### Save Reports

Save text report to file:
```bash
python3 git_history_analyzer.py --output report.txt
```

Save JSON report to file:
```bash
python3 git_history_analyzer.py --json report.json
```

Save both:
```bash
python3 git_history_analyzer.py --output report.txt --json report.json
```

### Search Different Directory

Analyze repos in a different location:
```bash
python3 git_history_analyzer.py --path /Users/henry/projects
```

## Command-Line Options

```
-d, --days DAYS         Number of days to look back (default: 7)
-p, --path PATH         Base path to search for repositories (default: ~/git)
-o, --output FILE       Save text report to file
-j, --json FILE         Save JSON report to file
-h, --help              Show help message
```

## Examples

### Example 1: Generate a weekly report and save it

```bash
python3 git_history_analyzer.py --days 7 --output weekly_report.txt
```

### Example 2: Generate a comprehensive report with both text and JSON formats

```bash
python3 git_history_analyzer.py \
  --days 14 \
  --output report.txt \
  --json report.json
```

### Example 3: Check today's commits

```bash
python3 git_history_analyzer.py --days 1
```

### Example 4: Analyze commits from a different directory

```bash
python3 git_history_analyzer.py --path ~/my-projects --days 30
```

## Output Format

### Text Report

The text report includes:
- Generation timestamp
- Analysis period (number of days)
- Author name/email
- Total number of commits across all repos
- Number of repositories with commits
- Detailed breakdown by repository including:
  - Commit hash (short form)
  - Commit date
  - Author name
  - Commit message subject
  - Commit body (if available)

### JSON Report

The JSON report includes structured data with:
- Generation timestamp
- Analysis parameters
- Author information
- Repository-by-repository commit details
- Easy to parse for further automation

## How It Works

1. **Discovers repositories**: Scans the base path for directories containing `.git` folders
2. **Retrieves commits**: Uses `git log` to get commits from each repository
3. **Filters by author**: Automatically filters commits by the current git user configuration
4. **Generates reports**: Creates human-readable and/or machine-readable reports

## Requirements

- Python 3.6+
- Git (command-line tool)
- Read access to all git repositories
- Flask (only for `web_app.py`)

## Smoke Test

Run a tiny web UI smoke test:

```bash
python3 smoke_test_web.py
```

## Author Configuration

The script automatically uses your git configuration to filter commits:

```bash
# View your current git user
git config --global user.name
git config --global user.email

# Update your git user if needed
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## Troubleshooting

### No repositories found
- Verify the path contains git repositories with `.git` directories
- Use `ls -la ~/git` to check what repositories exist
- Use `--path` option to specify a different location

### No commits found
- Verify you have made commits in the specified time period
- Check your git user configuration matches the commits
- Try increasing the `--days` parameter

### Permission denied errors
- Ensure you have read access to all repositories
- Check file permissions with `ls -la`

## License

Feel free to modify and use as needed.





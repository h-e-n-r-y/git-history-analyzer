#!/bin/bash
# Quick Start Guide for Git History Analyzer

# =============================================================================
# QUICK START - Run these commands to get started
# =============================================================================

# 1. Basic usage - analyze commits from the last 7 days
python3 ~/git/git-history-analyzer/git_history_analyzer.py

# 2. Analyze last 30 days
python3 ~/git/git-history-analyzer/git_history_analyzer.py --days 30

# 3. Save reports to files
python3 ~/git/git-history-analyzer/git_history_analyzer.py \
  --days 30 \
  --output report.txt \
  --json report.json

# 4. Use the wrapper script (make sure it's in your PATH)
alias analyze-git="python3 ~/git/git-history-analyzer/git_history_analyzer.py"

# Then you can use:
# analyze-git --days 7
# analyze-git --days 30 --output report.txt

# =============================================================================
# ADD TO YOUR SHELL CONFIGURATION
# =============================================================================

# For Fish shell (~/.config/fish/config.fish):
# set -gx PATH ~/git/git-history-analyzer $PATH

# For Bash/Zsh (~/.bashrc or ~/.zshrc):
# export PATH="$HOME/git/git-history-analyzer:$PATH"

# Then you can run from anywhere:
# analyze-git-history --days 7

# =============================================================================
# COMMON COMMANDS
# =============================================================================

# Show today's commits:
python3 ~/git/git-history-analyzer/git_history_analyzer.py --days 1

# Show this week's commits:
python3 ~/git/git-history-analyzer/git_history_analyzer.py --days 7

# Show this month's commits:
python3 ~/git/git-history-analyzer/git_history_analyzer.py --days 30

# Save weekly report:
python3 ~/git/git-history-analyzer/git_history_analyzer.py \
  --days 7 \
  --output weekly_report_$(date +%Y-%m-%d).txt

# Generate comprehensive report:
python3 ~/git/git-history-analyzer/git_history_analyzer.py \
  --days 30 \
  --output report.txt \
  --json report.json

# =============================================================================
# HELP
# =============================================================================

# View all available options:
python3 ~/git/git-history-analyzer/git_history_analyzer.py --help

# =============================================================================
# MORE INFORMATION
# =============================================================================

# See the README for detailed documentation:
cat ~/git/git-history-analyzer/README.md


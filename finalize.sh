#!/usr/bin/env bash
# Finalization script for house_price_api — run once in your own Terminal:
#   cd ~/Documents/house_price_api && bash finalize.sh
# (The agent sandbox cannot delete files or run git in ~/Documents, so this
#  handles the two steps that require an unsandboxed shell.)
set -euo pipefail
cd "$(dirname "$0")"

echo "==> Removing stray virtualenvs, caches, and nested zip"
rm -rf venv venve source __pycache__
find . -name ".DS_Store" -delete
rm -f house_price_api_submit_v1.zip .__perm_test.txt

echo "==> Initializing git (if not already a repo)"
if [ ! -d .git ]; then
  git init
fi
git add -A
git commit -m "Finalize house_price_api: add tests, requirements.txt; clean stray venvs; update README" || echo "(nothing to commit)"

echo
echo "==> Done. Current status:"
git log --oneline -5
echo
echo "Next (optional): install deps and run tests"
echo "  python -m venv .venv && source .venv/bin/activate"
echo "  pip install -r requirements.txt && pytest -q"
echo
echo "To push to GitHub:"
echo "  git remote add origin <your-repo-url>   # if not set"
echo "  git branch -M main && git push -u origin main"

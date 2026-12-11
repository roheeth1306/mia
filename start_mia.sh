#!/usr/bin/env bash
# Start MIA on macOS / Linux.
cd "$(dirname "$0")" || exit 1
if [ ! -d venv ]; then
  echo "Creating virtual environment..."
  python3 -m venv venv
fi
# shellcheck disable=SC1091
source venv/bin/activate
pip install -r requirements.txt
python chat.py "$@"

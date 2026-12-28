#!/bin/bash
set -e
cd "$(dirname "$0")"
echo "OpenPlot Studio 0.9.0 Alpha"
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then
  echo "Install Python 3.10 or later: https://www.python.org/downloads/macos/"
  exit 1
fi
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import bleak' >/dev/null 2>&1; then
  .venv/bin/python -m pip install -r requirements.txt
fi
.venv/bin/python -m openplot.studio "$@"

#!/usr/bin/env bash
# Fit-to-1-page wrapper — leaves chordpro2pdf.py untouched.
# Usage: ./convert_fit.sh /absolute/path/to/song.cho [1|2|auto] [--converter PATH]
# (default auto cols, v2 converter; --converter chordpro2pdf.py for v1 fallback)
# Output: output/<stem>_<cols>col_1page.pdf (or _fit.pdf if it cannot fit).
set -euo pipefail
cd "$(dirname "$0")"
exec .venv/bin/python fit1page.py "$@"

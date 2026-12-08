#!/usr/bin/env bash
# ChordPro converter wrapper — must run from this directory so the script
# finds NotoSansTC-Regular.ttf / NotoSansTC-Bold.ttf (it looks for them
# by bare filename in the current working directory).
# Usage:
#   ./convert.sh /absolute/path/to/song.cho [1|2|auto]   # v2, default auto cols
#   CHORDPRO_CONVERTER=chordpro2pdf.py ./convert.sh /path/to/song.cho [1|2]
# v2 is single-file only (Fix 3); v1 (fallback) also supports folder mode.
set -euo pipefail
cd "$(dirname "$0")"
exec .venv/bin/python "${CHORDPRO_CONVERTER:-chordpro2pdf_v3_8.py}" "$@"

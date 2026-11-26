#!/usr/bin/env bash
# SongBook Pro (.sbp) set -> combined PDF — leaves chordpro2pdf.py untouched.
# Usage: ./sbp_convert.sh /path/to/file.sbp [--cols 1|2|auto] [--converter PATH] [--no-fit] [--no-sbp-key] [--apply-keyshift] [--set NAME|INDEX] [--out PATH] [--work DIR]
# Default: first set, auto columns (converter v2), each song fit to 1 page, transposed by set keyOfset,
# displayed key = actual key from the .sbp numeric key (+ offset); content {key:} may be the original key.
# BPM/Time: SongBook TempoInt/timeSig first, then content tag (Fix 1). v1 fallback: --converter chordpro2pdf.py --cols 2.
set -euo pipefail
cd "$(dirname "$0")"
exec .venv/bin/python sbp_to_pdf.py "$@"

#!/usr/bin/env python3
"""Fit-to-1-page for the ChordPro converter (on demand).

Keeps Edwin's original chordpro2pdf.py completely untouched. This wrapper:
  1. Copies the .cho file and the fonts into a temp dir.
  2. Runs the converter at font-scale factors starting at 1.15
     (fill-the-page: short songs print larger), stepping down by 0.03
     to a floor of 0.70. Converters with --scale support (v4.0+) are run
     as-is with --scale FACTOR; older converters fall back to the legacy
     regex source-scaling (scaled copy in the temp dir, theme.json
     copied alongside).
  3. The first run whose output is exactly 1 page (and not OVERFLOW) is
     copied to output/<stem>_<cols>col_1page.pdf.
If nothing reaches 1 page by the floor, the smallest attempt is saved as
<stem>_<cols>col_fit.pdf and its page count is reported.

Usage: fit1page.py /path/to/song.cho [1|2|auto] [--converter PATH]
       [--mode normal|equal|lyrics]
(columns default auto; converter default chordpro2pdf_v4_0.py — pass
--converter chordpro2pdf.py for the preserved v1 fallback.)
Run via ./convert_fit.sh, which uses the converter venv.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
# Default converter is v3.8 (Edwin approved 2026-12-08); older versions
# preserved as fallbacks via --converter.
ORIGINAL = HERE / "chordpro2pdf_v4_0.py"
FONTS = ["NotoSansTC-Regular.ttf", "NotoSansTC-Bold.ttf",
         "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf",
         "JianpuASCII.ttf"]
# Fill-the-page (agreed 2026-11-26): try larger sizes first so short
# songs print bigger, shrinking only as needed. 1.15 .. 0.70.
FACTORS = [round(1.15 - 0.03 * i, 2) for i in range(16)]  # 1.15 .. 0.70


def supports_scale(converter: Path) -> bool:
    """v4.0+ converters accept --scale; older ones need regex scaling."""
    try:
        return '"--scale"' in converter.read_text(encoding="utf-8")
    except OSError:
        return False


def scaled_source(factor: float, converter: Path = ORIGINAL) -> str:
    """Legacy path for pre-v4.0 converters: rewrite font sizes in source."""
    src = converter.read_text(encoding="utf-8")

    def scale(m: re.Match) -> str:
        return f"{m.group(1)}{float(m.group(2)) * factor:.2f}"

    src = re.sub(r"(fontSize=)([\d.]+)", scale, src)
    src = re.sub(r"(leading=)([\d.]+)", scale, src)
    src = src.replace("l_leading = 12.5", f"l_leading = {12.5 * factor:.2f}")
    src = src.replace("l_leading = 16.5", f"l_leading = {16.5 * factor:.2f}")
    src = src.replace("l_size = 14 * 0.75", f"l_size = {14 * factor:.2f} * 0.75")
    src = src.replace("l_size = 14\n", f"l_size = {14 * factor:.2f}\n")
    return src


def page_count(pdf: Path) -> int:
    return len(PdfReader(str(pdf)).pages)


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="fit1page.py",
        description="Fit a ChordPro song to 1 page by font scaling.")
    ap.add_argument("song", help="Path to the .cho file")
    ap.add_argument("cols", nargs="?", default="auto", choices=["1", "2", "auto"],
                    help="Columns: 1, 2 or auto (default auto)")
    ap.add_argument("--converter", default=None,
                    help="Converter script (default chordpro2pdf_v4_0.py)")
    ap.add_argument("--mode", choices=["normal", "equal", "lyrics"], default="normal",
                    help="Output mode (default normal; equal forces 1 column, needs v4.0)")
    args = ap.parse_args()

    cho = Path(args.song).resolve()
    cols = args.cols
    mode = args.mode
    converter = Path(args.converter) if args.converter else ORIGINAL
    if not converter.is_absolute():
        converter = (HERE / converter).resolve()
    if not cho.is_file():
        print(f"Input not found: {cho}")
        return 2
    if not converter.is_file():
        print(f"Converter not found: {converter}")
        return 2

    out_dir = HERE / "output"
    out_dir.mkdir(exist_ok=True)
    use_scale = supports_scale(converter)

    def produced_candidates(work: Path):
        # v2 in auto mode names the output by the resolved column count.
        if cols == "auto":
            return [work / f"{cho.stem}_1col_lead_sheet.pdf",
                    work / f"{cho.stem}_2col_lead_sheet.pdf"]
        return [work / f"{cho.stem}_{cols}col_lead_sheet.pdf"]

    def resolved_cols(produced: Path) -> str:
        if cols != "auto":
            return cols
        return "1" if "_1col_" in produced.name else "2"

    with tempfile.TemporaryDirectory(prefix="chordpro-fit-") as tmp:
        work = Path(tmp)
        for f in FONTS:
            shutil.copy(HERE / f, work / f)
        if not use_scale:
            # Legacy scaled copy reads theme.json next to itself.
            theme = HERE / "theme.json"
            if theme.is_file():
                shutil.copy(theme, work / "theme.json")
        shutil.copy(cho, work / cho.name)

        best_pdf, best_pages, best_factor = None, None, None
        for factor in FACTORS:
            for cand in produced_candidates(work):
                if cand.exists():
                    cand.unlink()
            if use_scale:
                _cmd = [sys.executable, str(converter), cho.name, cols,
                        "--scale", f"{factor:.2f}"]
            else:
                (work / "chordpro2pdf_fit.py").write_text(
                    scaled_source(factor, converter), encoding="utf-8")
                _cmd = [sys.executable, "chordpro2pdf_fit.py", cho.name, cols]
            if mode != "normal":
                _cmd += ["--mode", mode]
            run = subprocess.run(
                _cmd,
                cwd=work, capture_output=True, text=True,
            )
            produced = next((c for c in produced_candidates(work) if c.exists()), None)
            if run.returncode != 0 or produced is None:
                print(f"factor {factor:.2f}: run failed\n{run.stdout}\n{run.stderr}")
                return 1
            pages = page_count(produced)
            best_pdf, best_pages, best_factor = Path(produced), pages, factor
            overflow = "OVERFLOW" in (run.stdout or "")
            print(f"factor {factor:.2f}: {pages} page(s){' (line overflow)' if overflow else ''}")
            if pages == 1 and not overflow:
                dest = out_dir / f"{cho.stem}_{resolved_cols(produced)}col_1page.pdf"
                shutil.copy(produced, dest)
                print(f"Fit to 1 page at factor {factor:.2f}: {dest}")
                return 0

        dest = out_dir / f"{cho.stem}_{resolved_cols(best_pdf)}col_fit.pdf"
        shutil.copy(best_pdf, dest)
        print(f"Could not reach 1 page (floor factor {best_factor:.2f} gave {best_pages} pages): {dest}")
        return 0


if __name__ == "__main__":
    sys.exit(main())

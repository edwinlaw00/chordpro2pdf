#!/usr/bin/env python3
"""SongBook Pro (.sbp / .sbpbackup) set -> one combined PDF.

Created 2026-11-25 at Edwin's request, after the manual run on
2026-12-12_P-Mall__2026-12-12.sbp. Edwin's chordpro2pdf.py (v1) is NOT
touched: this script only orchestrates the existing pieces —

  1. Extract   : open the .sbp (a ZIP), read dataFile.txt (first line is a
                 version string, the rest is JSON with songs/sets/folders),
                 pick a set, sort its contents by Order, and write each
                 song's ChordPro `content` verbatim to a .cho file.
  2. Key label : Edwin's rule (2026-11-25): the {key:} line inside a song's
                 ChordPro content may hold the ORIGINAL key (e.g. Go Tell it
                 on the Mountain: {key: A}, chords dropped to G) and must be
                 kept as-is in the .cho file. The ACTUAL key of the stored
                 chords is defined by the .sbp song record's numeric `key`
                 field (Go Tell: 10 = G). The PDF must display the actual
                 key, so ONLY the for_pdf copy's {key:} label is rewritten
                 here in sbp_to_pdf.py — the extracted .cho stays verbatim
                 and the converter script is unchanged.
                 Multi-key content (e.g. 願 {key: G>A}) keeps its ">..."
                 modulation parts: the whole string is shifted so its first
                 part matches the .sbp numeric key, preserving the intervals
                 between parts. Blank {key:} becomes the .sbp key.
  3. Transpose : if a set entry has a non-zero `keyOfset` (semitones), the
                 chords are transposed by THAT offset only (the stored
                 chords already match the .sbp numeric key), using
                 transpose_cho.py's transpose_cho() — e.g. 願 in the P-Mall
                 set has keyOfset 7, actual key G>A, so it becomes D>E.
                 The displayed key is actual key + offset. Songs with
                 offset 0 keep their chords unchanged. If no actual key can
                 be determined and the offset is non-zero, that song is
                 converted untransposed and a warning is printed.
  4. Convert   : each .cho is converted with the existing converter —
                 by default fit-to-1-page (fit1page.py), or with --no-fit
                 the v1 converter as-is. PDF-type songs (type 2, content is
                 a .pdf filename stored under pdf/ in the .sbp, numeric key
                 -1) are included as-is in set order — PDFs cannot be
                 transposed or refitted.
  5. Combine   : the per-song PDFs are merged with pypdf in set order into
                 a single PDF.

Song-level KeyShift: HONOURED by default (Edwin, 2026-12-17: "Honour
keyshift if the info exist from now on"). A non-zero KeyShift is added
to the song's offset (on top of any set keyOfset) and noted in the run
summary. This supersedes the 2026-11-25 rule (愛在陽光空氣中, KeyShift 9,
showed F as both played and original key, so KeyShift was ignored);
counter-evidence 2026-12-06 (每當變幻時 play key = numeric + KeyShift)
and 2026-12-17 (如願 KeyShift +3) led Edwin to flip the rule.
--ignore-keyshift restores the old behaviour for a specific file;
--apply-keyshift is accepted as a no-op for compatibility.

SongBook numeric key decoding (song["key"]):
  SongBook Pro stores the key as an undocumented numeric code. The mapping
  below is inferred and verified against Edwin's files, where
  3 = C (Christmas / We Are the World, chords in C) and 10 = G (Go Tell,
  chords in G, confirmed by Edwin; 願, chords in G) in the P-Mall file, and
  in the 2026-12-17 MNW Dinner file: 0=A, 5=D, 8=F (all matching content
  {key:} and chords), 18=Cm (紗籠女郎, content Cm, chords Cm) and 22=Em
  (情迷Milano, content Em; 再共舞, content Gm original, chords Em actual).
  It is a chromatic list starting at A: 0=A, 1=Bb, 2=B, 3=C, 4=C#, 5=D,
  6=D#/Eb, 7=E, 8=F, 9=F#, 10=G, 11=Ab, with 12-23 the minor keys in
  relative-minor order (12=F#m, 13=Gm, ..., 23=Fm). Major naturals
  A/C/D/F/G and minors Cm/Em are verified; accidental spellings
  (Db vs C#, Eb vs D#, Gb vs F#) are NOT yet verified against a SongBook
  Pro file — preferred standard key spellings are used (Db, Eb, Ab, Bb,
  F#). If a displayed key ever looks wrong, use --no-sbp-key to fall back
  to the content {key:} only, and tell Muse the correct SongBook key list
  so this table can be fixed. Missing/out-of-range numeric keys (e.g. -1
  for PDF songs) fall back to the content {key:}.

Capo values are reported in the summary but do not change the printed
chords, matching how the v1 converter treats .cho files.

Usage:
    sbp_to_pdf.py <file.sbp> [--cols 1|2|auto] [--converter PATH] [--no-fit]
                  [--no-sbp-key] [--apply-keyshift] [--set NAME|INDEX]
                  [--out PATH] [--work DIR]

Run via ./sbp_convert.sh, which uses the converter venv.

Defaults:
  - --cols auto, fit each song to 1 page, display actual key from .sbp.
  - --converter defaults to chordpro2pdf_v4_0.py (auto columns, theme
    colours, header labels omitted when a value is missing); pass
    --converter chordpro2pdf.py for the preserved v1 fallback.
  - BPM / time (Fix 1, 2026-11-25): SongBook TempoInt / timeSig first,
    then the content {tempo:} / {time:} tag, else missing — written into
    the for_pdf copy only; extracted .cho files stay verbatim.
  - Set: the first set in the file (or all songs in file order if the file
    has no sets). Use --set to pick another set by name or 0-based index.
  - Work folder: input/sbp_<set name>/ with extracted .cho files (verbatim),
    plus a for_pdf/ subfolder holding the exact .cho files that were
    converted (key label set to actual/performance key, transposed where
    the set offset requires it).
  - Combined PDF: output/<set name>_set_<cols>col_1page.pdf
    (with --no-fit: output/<set name>_set_<cols>col.pdf;
    with --cols auto: output/<set name>_set_auto_1page.pdf).
  - Individual song PDFs stay in output/ as produced by the converter.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from transpose_cho import transpose_cho  # noqa: E402
from sbp_common import (  # noqa: E402
    choose_bpm,
    choose_time,
    key_plan,
    load_sbp,
    load_sbp_pdf,
    plan_set,
    resolve_offset,
    safe_stem,
    set_key_label,
    set_tag,
    target_key_for_offset,
)
from pypdf import PdfReader, PdfWriter  # noqa: E402

def convert_one(cho: Path, cols: str, fit: bool, converter: Path | None = None, mode: str = "normal") -> Path:
    """Convert one .cho via the converter; return the PDF path."""
    converter = converter or (HERE / "chordpro2pdf_v4_0.py")
    out_dir = HERE / "output"
    out_dir.mkdir(exist_ok=True)
    # v2 in auto mode names outputs by the resolved column count.
    col_options = ("1", "2") if cols == "auto" else (cols,)
    if fit:
        for c in (1, 2):
            for suffix in (f"{c}col_1page.pdf", f"{c}col_fit.pdf"):
                stale = out_dir / f"{cho.stem}_{suffix}"
                if stale.is_file():
                    stale.unlink()
        run = subprocess.run(
            [sys.executable, str(HERE / "fit1page.py"), str(cho), cols,
             "--converter", str(converter)] + (["--mode", mode] if mode != "normal" else []),
            capture_output=True, text=True,
        )
        print(run.stdout.strip())
        if run.returncode != 0:
            raise RuntimeError(f"fit1page failed for {cho.name}:\n{run.stderr}")
        for c in col_options:
            for suffix in (f"{c}col_1page.pdf", f"{c}col_fit.pdf"):
                pdf = out_dir / f"{cho.stem}_{suffix}"
                if pdf.is_file():
                    return pdf
        raise RuntimeError(f"No PDF produced for {cho.name}")
    else:
        # Converter writes next to its input; run it on our work copy, then collect.
        run = subprocess.run(
            [sys.executable, str(converter), str(cho), cols] + (["--mode", mode] if mode != "normal" else []),
            cwd=HERE, capture_output=True, text=True,
        )
        if run.returncode != 0:
            raise RuntimeError(f"{converter.name} failed for {cho.name}:\n{run.stdout}\n{run.stderr}")
        for c in col_options:
            produced = cho.with_name(f"{cho.stem}_{c}col_lead_sheet.pdf")
            if produced.is_file():
                dest = out_dir / produced.name
                shutil.copy(produced, dest)
                return dest
        raise RuntimeError(f"No PDF produced for {cho.name}")


def main() -> int:
    ap = argparse.ArgumentParser(description="SongBook Pro set -> combined PDF")
    ap.add_argument("sbp", help="Path to the .sbp / .sbpbackup file")
    ap.add_argument("--cols", choices=["1", "2", "auto"], default="auto",
                    help="Columns per song (default auto; auto needs converter v2)")
    ap.add_argument("--converter", default=None,
                    help="Converter script path (default chordpro2pdf_v4_0.py; use chordpro2pdf.py for the v1 fallback)")
    ap.add_argument("--fit", dest="fit", action="store_true", default=True,
                    help="Fit each song to 1 page (default; applies to all PDF modes)")
    ap.add_argument("--no-fit", dest="fit", action="store_false", help="Do not fit each song to 1 page")
    ap.add_argument("--mode", choices=["normal", "equal", "lyrics"], default="normal",
                    help="Output mode (default normal; equal forces 1 column, need converter v4.0)")
    ap.add_argument("--no-sbp-key", action="store_true",
                    help="Ignore the .sbp numeric key; display the content {key:} only (old behaviour)")
    ap.add_argument("--apply-keyshift", action="store_true",
                    help="Accepted for compatibility; KeyShift is honoured by default since 2026-12-17")
    ap.add_argument("--ignore-keyshift", action="store_true",
                    help="Ignore song KeyShift (pre-2026-12-17 behaviour)")
    ap.add_argument("--set", dest="set_sel", default=None, help="Set name or 0-based index (default: first set)")
    ap.add_argument("--out", default=None, help="Combined PDF output path")
    ap.add_argument("--work", default=None, help="Work folder for extracted .cho files")
    args = ap.parse_args()

    converter = Path(args.converter) if args.converter else (HERE / "chordpro2pdf_v4_0.py")
    if not converter.is_absolute():
        converter = (HERE / converter).resolve()
    if not converter.is_file():
        print(f"Converter not found: {converter}")
        return 2
    if args.cols == "auto" and converter.name == "chordpro2pdf.py":
        print("Error: --cols auto needs converter v2 or v3 (pass --converter chordpro2pdf_v4_0.py).")
        return 2

    sbp_path = Path(args.sbp)
    if not sbp_path.is_file():
        print(f"Input not found: {sbp_path}")
        return 2

    data = load_sbp(sbp_path)
    set_name, plan, in_set_mode, plan_error = plan_set(
        data, args.set_sel, sbp_path.stem,
        honour_keyshift_no_set=not args.ignore_keyshift)
    if plan_error:
        print(plan_error)
        return 2

    if not plan:
        print("No songs to convert.")
        return 1

    work = Path(args.work) if args.work else HERE / "input" / f"sbp_{safe_stem(set_name)}"
    for_pdf = work / "for_pdf"
    for_pdf.mkdir(parents=True, exist_ok=True)

    print(f"Set: {set_name} — {len(plan)} song(s), {args.cols} col, fit={'yes' if args.fit else 'no'}, mode={args.mode}"
          f"{', sbp-key display OFF' if args.no_sbp_key else ''}")
    pdfs = []
    summary = []
    for idx, (song, offset, capo) in enumerate(plan, start=1):
        name = song.get("name") or f"Song {song.get('Id')}"
        stem = f"{idx:02d}_{safe_stem(name)}"
        content = song.get("content", "")

        # PDF-type songs: include the attached PDF as-is, in set order.
        # Lyrics-only mode skips them (Edwin, 2026-12-22).
        if song.get("type") == 2 or content.strip().lower().endswith(".pdf"):
            if args.mode == "lyrics":
                print(f"  {idx}. {name} — PDF song, skipped in lyrics-only mode")
                summary.append((idx, name, "(PDF song)", song.get("key"), None, offset, "(skipped)", capo, 0, "PDF song skipped in lyrics-only mode"))
                continue
            pdf_bytes = load_sbp_pdf(sbp_path, Path(content.strip()).name)
            if pdf_bytes is None:
                print(f"  {idx}. {name} — WARNING: PDF song but attached PDF not found in .sbp — skipped")
                summary.append((idx, name, "(PDF song)", song.get("key"), None, offset, "(missing)", capo, 0, "attached PDF missing"))
                continue
            (work / f"{stem}.pdf").write_bytes(pdf_bytes)
            dest_pdf = HERE / "output" / f"{stem}.pdf"
            dest_pdf.write_bytes(pdf_bytes)
            pages = len(PdfReader(str(dest_pdf)).pages)
            pdfs.append(dest_pdf)
            note = "PDF song included as-is" + (f"; set offset {offset:+d} cannot transpose a PDF" if offset else "")
            summary.append((idx, name, "(PDF song)", song.get("key"), None, offset, "(as-is)", capo, pages, note))
            print(f"  {idx}. {name} — PDF song, included as-is — {pages} page(s) — {note}")
            continue

        extracted = work / f"{stem}.cho"
        extracted.write_text(content, encoding="utf-8")  # verbatim, {key:} untouched

        # Song-level KeyShift: honoured by default (Edwin, 2026-12-17),
        # added on top of any set keyOfset; --ignore-keyshift opts out.
        # (No-set mode already folded KeyShift into the plan offset.)
        offset, keyshift = resolve_offset(
            song, offset, in_set_mode, honour_keyshift=not args.ignore_keyshift)
        ks_note = ""
        if keyshift:
            if args.ignore_keyshift:
                ks_note = f"NOTE: song KeyShift {keyshift:+d} ignored (--ignore-keyshift)"
            else:
                ks_note = f"KeyShift {keyshift:+d} applied"

        # Actual/display key ({basekey:} rule, numeric-key alignment,
        # offset transposition) — shared logic in sbp_common.key_plan.
        kp = key_plan(song, content, offset, use_sbp_key=not args.no_sbp_key)
        content_key = kp["content_key"]
        base_key = kp["base_key"]
        sbp_key_name = kp["sbp_key_name"]
        actual_whole = kp["actual_whole"]
        display_whole = kp["display_whole"]
        final_text = kp["text"]
        note = ""
        if kp["transpose_error"] is not None:
            note = f"WARNING: could not transpose ({kp['transpose_error']}); converted untransposed"
        elif not actual_whole and offset:
            note = "WARNING: offset set but no actual key known; converted untransposed"

        # Fix 1: BPM / time from SongBook first, then content tag, else
        # missing (tag removed from the for_pdf copy only; extracted
        # .cho stays verbatim).
        bpm, bpm_source = choose_bpm(song, content)
        time_sig, time_source = choose_time(song, content)
        final_text = set_tag(final_text, "tempo", bpm)
        final_text = set_tag(final_text, "time", time_sig)

        # v3.2: pass SongBook subTitle / Url to the converter via tags
        # (for_pdf copy only; extracted .cho stays verbatim).
        _sub = (song.get("subTitle") or "").strip()
        if _sub and not re.search(r"\{subtitle:", final_text, re.IGNORECASE):
            final_text = set_tag(final_text, "subtitle", _sub)
        _url = (song.get("Url") or "").strip()
        if _url and not re.search(r"\{url:", final_text, re.IGNORECASE):
            final_text = set_tag(final_text, "url", _url)
        # v3.6: Capo (set entry's in set mode, else song's). Chords are
        # transposed DOWN by the capo (shape chords); {key:} stays the
        # sounding key; header shows "Capo: N (shape key)".
        if capo and display_whole and not re.search(r"\{capo:", final_text, re.IGNORECASE):
            shape_whole = target_key_for_offset(display_whole, -capo)
            try:
                final_text = transpose_cho(final_text, shape_whole)
                final_text = set_key_label(final_text, display_whole)
                final_text = set_tag(final_text, "capo", f"{capo} ({shape_whole})")
            except ValueError as e:
                note = (note + " " if note else "") + f"WARNING: capo transpose failed ({e}); chords untransposed"
                final_text = set_tag(final_text, "capo", str(capo))
        # v3.6: original key = content {key:} when it differs from the
        # displayed play key (for_pdf copy only).
        if content_key and display_whole and content_key != display_whole \
                and not re.search(r"\{origkey:", final_text, re.IGNORECASE):
            final_text = set_tag(final_text, "origkey", content_key)

        final_cho = for_pdf / f"{stem}.cho"
        final_cho.write_text(final_text, encoding="utf-8")

        pdf = convert_one(final_cho.resolve(), args.cols, fit=args.fit,
                          converter=converter, mode=args.mode)
        pages = len(PdfReader(str(pdf)).pages)
        pdfs.append(pdf)
        if ks_note:
            note = f"{note} — {ks_note}" if note else ks_note
        summary.append((idx, name, content_key, song.get("key"), sbp_key_name, offset, display_whole, capo, pages, note))
        sbp_part = f"sbp {song.get('key')}={sbp_key_name}" if sbp_key_name else "sbp key n/a"
        print(f"  {idx}. {name} — content {{key: {content_key or '(blank)'}}}{f' {{basekey: {base_key}}}' if base_key else ''}, {sbp_part}, offset {offset:+d}"
              f" -> display {display_whole or '(blank)'}, BPM {bpm or '(none)'} ({bpm_source}),"
              f" Time {time_sig or '(none)'} ({time_source})"
              f"{f' capo {capo}' if capo else ''} — {pages} page(s){' — ' + note if note else ''}")

    cols_label = "auto" if args.cols == "auto" else f"{args.cols}col"
    out = Path(args.out) if args.out else HERE / "output" / f"{safe_stem(set_name)}_set_{cols_label}{'_1page' if args.fit else ''}.pdf"
    writer = PdfWriter()
    for pdf in pdfs:
        writer.append(str(pdf))
    with open(out, "wb") as fh:
        writer.write(fh)
    writer.close()

    total = len(PdfReader(str(out)).pages)
    expected = sum(s[8] for s in summary)
    print(f"Combined PDF: {out} — {total} page(s) (expected {expected})")
    print(f"Extracted .cho files: {work}")
    return 0 if total == expected else 1


if __name__ == "__main__":
    sys.exit(main())

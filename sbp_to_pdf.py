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

Song-level KeyShift: a song record may carry a non-zero KeyShift (seen
2026-11-25: 愛在陽光空氣中, key F, KeyShift 9). Edwin verified in SongBook
that this song shows F as BOTH its played key and its original key, so
KeyShift is NOT a display transposition and must be IGNORED (its meaning
is unknown — possibly a stale/internal value). It is flagged in the run
summary when non-zero; --apply-keyshift exists only as an opt-in override
and should not be used unless Edwin says otherwise for a specific file.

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
  - --converter defaults to chordpro2pdf_v3_8.py (auto columns, theme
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
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from transpose_cho import (  # noqa: E402
    BASE_PC,
    FLAT_KEYS,
    FLAT_NAMES,
    KEY_RE,
    SHARP_NAMES,
    parse_key_root,
    transpose_cho,
)
from pypdf import PdfReader, PdfWriter  # noqa: E402

# Preferred standard key spellings by pitch class (C=0).
MAJOR_BY_PC = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
MINOR_BY_PC = ["Cm", "C#m", "Dm", "Ebm", "Em", "Fm", "F#m", "Gm", "G#m", "Am", "Bbm", "Bm"]


def decode_sbp_key(n) -> str | None:
    """Decode SongBook Pro's numeric song key. See module docstring."""
    if not isinstance(n, int) or isinstance(n, bool):
        return None
    if 0 <= n <= 11:  # major, chromatic from A (A=0 ... G=10)
        return MAJOR_BY_PC[(n + 9) % 12]
    if 12 <= n <= 23:  # minor, relative-minor order (F#m=12 ... Fm=23)
        return MINOR_BY_PC[(n - 12 + 6) % 12]
    return None


def load_sbp(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if "dataFile.txt" not in names:
            raise ValueError(f"No dataFile.txt inside {path.name} (found: {names})")
        raw = z.read("dataFile.txt").decode("utf-8")
    # First line is a version string ("1.0"); the rest is JSON. Tolerate a
    # file that is pure JSON too. strict=False: SongBook sometimes writes
    # literal control characters (e.g. raw newlines) inside JSON strings
    # (seen in 2026-12-17_MNW_Dinner__2026-12-17.sbp).
    try:
        return json.loads(raw, strict=False)
    except json.JSONDecodeError:
        return json.loads("\n".join(raw.splitlines()[1:]), strict=False)


def load_sbp_pdf(path: Path, pdf_name: str) -> bytes | None:
    """Return the bytes of an attached PDF song (pdf/<name>) from the .sbp."""
    with zipfile.ZipFile(path) as z:
        for candidate in (f"pdf/{pdf_name}", pdf_name):
            if candidate in z.namelist():
                return z.read(candidate)
    return None


def safe_stem(name: str) -> str:
    stem = re.sub(r'[\\/:*?"<>|]', "_", name.strip())
    stem = re.sub(r"\s+", "_", stem)
    return stem.strip("._") or "song"


def target_key_for_offset(source_whole: str, offset: int) -> str:
    """Transpose every '>'-part of a source key string by `offset` semitones."""
    parts = []
    for part in source_whole.split(">"):
        part = part.strip()
        _, pc, is_minor = parse_key_root(part)
        new_pc = (pc + offset) % 12
        sharp = SHARP_NAMES[new_pc] + ("m" if is_minor else "")
        flat = FLAT_NAMES[new_pc] + ("m" if is_minor else "")
        # Prefer flat spelling when the flat name is a standard flat key.
        parts.append(flat if flat in FLAT_KEYS or "b" in flat else sharp)
    return ">".join(parts)


def align_whole_key(content_whole: str, sbp_key_name: str) -> str:
    """Actual whole key: shift content's whole key so part 1 = .sbp key.

    Preserves ">..." modulation parts and their intervals. Blank or
    unparsable content key -> the .sbp key alone.
    """
    if not content_whole:
        return sbp_key_name
    parts = [p.strip() for p in content_whole.split(">")]
    try:
        _, first_pc, _ = parse_key_root(parts[0])
        _, sbp_pc, _ = parse_key_root(sbp_key_name)
    except ValueError:
        return sbp_key_name
    shift = (sbp_pc - first_pc) % 12
    if shift == 0 and len(parts) > 1:
        return content_whole  # already aligned; keep Edwin's exact spelling
    out = [sbp_key_name]
    for part in parts[1:]:
        out.append(target_key_for_offset(part, shift))
    return ">".join(out)


def set_key_label(text: str, whole_key: str) -> str:
    """Set every {key:} in text to whole_key, inserting one if none exists."""
    if KEY_RE.search(text):
        return KEY_RE.sub(lambda m: "{key: " + whole_key + "}", text)
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"\{\s*title\s*:", line, re.IGNORECASE):
            lines.insert(i + 1, "{key: " + whole_key + "}")
            return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    return "{key: " + whole_key + "}\n" + text


# --- Fix 1 (2026-11-25): BPM / time signature source priority -----------
# SongBook Pro first (TempoInt / timeSig), then the ChordPro tag
# ({tempo:} / {time:}), else missing (tag removed; converter v2 then
# omits the label entirely). TempoInt 0 and timeSig '' count as missing.
# A {tempo:} tag with no number (e.g. "{tempo: bpm}") counts as missing.
TEMPO_RE = re.compile(r"\{\s*tempo\s*:\s*([^}]*)\}", re.IGNORECASE)
TIME_RE = re.compile(r"\{\s*time\s*:\s*([^}]*)\}", re.IGNORECASE)


def clean_bpm(value) -> str | None:
    """First number in a tempo value as a clean string, else None."""
    if value is None:
        return None
    m = re.search(r"\d+(?:\.\d+)?", str(value))
    if not m:
        return None
    num = float(m.group(0))
    return str(int(num)) if num == int(num) else str(num)


def choose_bpm(song: dict, content: str) -> tuple[str | None, str]:
    """(bpm, source): SongBook TempoInt first, then content {tempo:}."""
    tempo_int = song.get("TempoInt") or 0
    if isinstance(tempo_int, (int, float)) and tempo_int > 0:
        return clean_bpm(tempo_int), "sbp"
    m = TEMPO_RE.search(content)
    bpm = clean_bpm(m.group(1)) if m else None
    return bpm, "content" if bpm else "missing"


def choose_time(song: dict, content: str) -> tuple[str | None, str]:
    """(time_sig, source): SongBook timeSig first, then content {time:}."""
    sbp_time = (song.get("timeSig") or "").strip()
    if sbp_time:
        return sbp_time, "sbp"
    m = TIME_RE.search(content)
    content_time = m.group(1).strip() if m else ""
    return (content_time, "content") if content_time else (None, "missing")


def set_tag(text: str, name: str, value: str | None) -> str:
    """Set every {name:} in text to value, or remove them if value is None.
    Inserts after {title:} when setting a value and no tag exists."""
    tag_re = re.compile(r"\{\s*" + re.escape(name) + r"\s*:\s*[^}]*\}", re.IGNORECASE)
    if value is None:
        return tag_re.sub("", text)
    if tag_re.search(text):
        return tag_re.sub(lambda m: "{" + name + ": " + value + "}", text)
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"\{\s*title\s*:", line, re.IGNORECASE):
            lines.insert(i + 1, "{" + name + ": " + value + "}")
            return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    return "{" + name + ": " + value + "}\n" + text


def convert_one(cho: Path, cols: str, fit: bool, converter: Path | None = None) -> Path:
    """Convert one .cho via the converter; return the PDF path."""
    converter = converter or (HERE / "chordpro2pdf_v3_8.py")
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
             "--converter", str(converter)],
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
            [sys.executable, str(converter), str(cho), cols],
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
                    help="Converter script path (default chordpro2pdf_v3_8.py; use chordpro2pdf.py for the v1 fallback)")
    ap.add_argument("--no-fit", action="store_true", help="Do not fit each song to 1 page")
    ap.add_argument("--no-sbp-key", action="store_true",
                    help="Ignore the .sbp numeric key; display the content {key:} only (old behaviour)")
    ap.add_argument("--apply-keyshift", action="store_true",
                    help="Add each song's KeyShift to its offset (default: ignore KeyShift — verified 2026-11-25 not to be a display transposition)")
    ap.add_argument("--set", dest="set_sel", default=None, help="Set name or 0-based index (default: first set)")
    ap.add_argument("--out", default=None, help="Combined PDF output path")
    ap.add_argument("--work", default=None, help="Work folder for extracted .cho files")
    args = ap.parse_args()

    converter = Path(args.converter) if args.converter else (HERE / "chordpro2pdf_v3_8.py")
    if not converter.is_absolute():
        converter = (HERE / converter).resolve()
    if not converter.is_file():
        print(f"Converter not found: {converter}")
        return 2
    if args.cols == "auto" and converter.name == "chordpro2pdf.py":
        print("Error: --cols auto needs converter v2 or v3 (pass --converter chordpro2pdf_v3_8.py).")
        return 2

    sbp_path = Path(args.sbp)
    if not sbp_path.is_file():
        print(f"Input not found: {sbp_path}")
        return 2

    data = load_sbp(sbp_path)
    songs_by_id = {s.get("Id"): s for s in data.get("songs", [])}
    sets = data.get("sets", [])

    if sets:
        if args.set_sel is None:
            chosen = sets[0]
        elif args.set_sel.isdigit():
            chosen = sets[int(args.set_sel)]
        else:
            matches = [s for s in sets if s.get("details", {}).get("name") == args.set_sel]
            if not matches:
                print(f"No set named {args.set_sel!r}. Sets: {[s.get('details', {}).get('name') for s in sets]}")
                return 2
            chosen = matches[0]
        set_name = chosen.get("details", {}).get("name") or sbp_path.stem
        entries = sorted(chosen.get("contents", []), key=lambda c: c.get("Order", 0))
        plan = []
        for e in entries:
            song = songs_by_id.get(e.get("SongId"))
            if song is None:
                print(f"WARNING: set entry SongId {e.get('SongId')} not found in songs — skipped")
                continue
            plan.append((song, e.get("keyOfset", 0) or 0, e.get("Capo", 0) or 0))
    else:
        set_name = sbp_path.stem
        # No sets: no set offset. KeyShift is ignored (verified 2026-11-25
        # not to be a display transposition) unless --apply-keyshift.
        plan = [(s, (s.get("KeyShift", 0) or 0) if args.apply_keyshift else 0,
                 s.get("Capo", 0) or 0) for s in data.get("songs", [])]

    if not plan:
        print("No songs to convert.")
        return 1

    work = Path(args.work) if args.work else HERE / "input" / f"sbp_{safe_stem(set_name)}"
    for_pdf = work / "for_pdf"
    for_pdf.mkdir(parents=True, exist_ok=True)

    print(f"Set: {set_name} — {len(plan)} song(s), {args.cols} col, fit={'no' if args.no_fit else 'yes'}"
          f"{', sbp-key display OFF' if args.no_sbp_key else ''}")
    pdfs = []
    summary = []
    in_set_mode = bool(sets)
    for idx, (song, offset, capo) in enumerate(plan, start=1):
        name = song.get("name") or f"Song {song.get('Id')}"
        stem = f"{idx:02d}_{safe_stem(name)}"
        content = song.get("content", "")

        # PDF-type songs: include the attached PDF as-is, in set order.
        if song.get("type") == 2 or content.strip().lower().endswith(".pdf"):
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

        # Song-level KeyShift: verified NOT a display transposition
        # (Edwin, 2026-11-25) — ignored unless --apply-keyshift.
        keyshift = song.get("KeyShift", 0) or 0
        effective_offset = offset
        ks_note = ""
        if keyshift:
            if in_set_mode and args.apply_keyshift:
                effective_offset = offset + keyshift
                ks_note = f"KeyShift {keyshift:+d} applied (--apply-keyshift)"
            elif in_set_mode:
                ks_note = f"NOTE: song KeyShift {keyshift:+d} ignored (verified not a display transposition)"
            elif args.apply_keyshift:
                ks_note = f"KeyShift {keyshift:+d} applied (--apply-keyshift)"
            else:
                ks_note = f"NOTE: song KeyShift {keyshift:+d} ignored (verified not a display transposition)"
        offset = effective_offset

        src_match = KEY_RE.search(content)
        content_key = src_match.group(1).strip() if src_match else ""
        # v3.8 (Edwin, 2026-12-04): {basekey:} = the actual key string of
        # the stored chords (modulation base). When present it replaces
        # {key:} as the string aligned to the SongBook numeric key;
        # {key:} stays the original for "(orig ...)" display. Changing
        # the key in SongBook Pro's UI still works with no content edit.
        base_match = re.search(r"\{basekey:\s*([^}]*)\}", content, re.IGNORECASE)
        base_key = base_match.group(1).strip() if base_match else ""
        actual_src = base_key if base_key else content_key
        sbp_key_name = None if args.no_sbp_key else decode_sbp_key(song.get("key"))
        if sbp_key_name:
            actual_whole = align_whole_key(actual_src, sbp_key_name)
        else:
            actual_whole = actual_src

        note = ""
        if actual_whole:
            display_whole = target_key_for_offset(actual_whole, offset) if offset else actual_whole
            text_actual = set_key_label(content, actual_whole)
            if offset:
                try:
                    final_text = transpose_cho(text_actual, display_whole)
                except ValueError as e:
                    note = f"WARNING: could not transpose ({e}); converted untransposed"
                    final_text = text_actual
                    display_whole = actual_whole
            else:
                final_text = text_actual
        else:
            display_whole = ""
            final_text = content
            if offset:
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

        pdf = convert_one(final_cho.resolve(), args.cols, fit=not args.no_fit,
                          converter=converter)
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
    out = Path(args.out) if args.out else HERE / "output" / f"{safe_stem(set_name)}_set_{cols_label}{'_1page' if not args.no_fit else ''}.pdf"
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

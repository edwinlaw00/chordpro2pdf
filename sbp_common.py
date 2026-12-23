#!/usr/bin/env python3
"""Shared SongBook Pro (.sbp) logic for sbp_to_pdf.py and sbp_to_text.py.

Extracted 2026-12-20 (v4.0 refactor) from the duplicated copies in both
scripts; behaviour preserved exactly. KeyShift handling is parameterized
by the caller: the PDF path honours KeyShift by default (Edwin,
2026-12-17); the text path currently ignores it — that difference is
deliberate and undecided, do not unify without Edwin's word.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from transpose_cho import (  # noqa: E402
    FLAT_KEYS,
    FLAT_NAMES,
    KEY_RE,
    SHARP_NAMES,
    parse_key_root,
    transpose_cho,
)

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


BASEKEY_RE = re.compile(r"\{basekey:\s*([^}]*)\}", re.IGNORECASE)


def plan_set(data: dict, set_sel, sbp_stem: str, honour_keyshift_no_set: bool):
    """Resolve which songs to convert, in order.

    Returns (set_name, plan, in_set_mode, error) where plan is a list of
    (song, offset, capo) and error is a message string or None. In set
    mode offset is the entry keyOfset; with no sets, offset is the song
    KeyShift when honour_keyshift_no_set (PDF path), else 0 (text path).
    """
    songs_by_id = {s.get("Id"): s for s in data.get("songs", [])}
    sets = data.get("sets", [])
    if sets:
        if set_sel is None:
            chosen = sets[0]
        elif set_sel.isdigit():
            chosen = sets[int(set_sel)]
        else:
            matches = [s for s in sets if s.get("details", {}).get("name") == set_sel]
            if not matches:
                return None, None, True, (
                    f"No set named {set_sel!r}. "
                    f"Sets: {[s.get('details', {}).get('name') for s in sets]}")
            chosen = matches[0]
        set_name = chosen.get("details", {}).get("name") or sbp_stem
        entries = sorted(chosen.get("contents", []), key=lambda c: c.get("Order", 0))
        plan = []
        for e in entries:
            song = songs_by_id.get(e.get("SongId"))
            if song is None:
                print(f"WARNING: set entry SongId {e.get('SongId')} not found in songs — skipped")
                continue
            plan.append((song, e.get("keyOfset", 0) or 0, e.get("Capo", 0) or 0))
        return set_name, plan, True, None
    plan = [(s, (s.get("KeyShift", 0) or 0) if honour_keyshift_no_set else 0,
             s.get("Capo", 0) or 0) for s in data.get("songs", [])]
    return sbp_stem, plan, False, None


def resolve_offset(song: dict, offset: int, in_set_mode: bool, honour_keyshift: bool):
    """Fold song KeyShift into offset. Returns (offset, keyshift).

    PDF path honours KeyShift (added on top of set keyOfset in set mode;
    already folded into the plan offset in no-set mode). Text path passes
    honour_keyshift=False and the offset is unchanged.
    """
    keyshift = song.get("KeyShift", 0) or 0
    if keyshift and honour_keyshift and in_set_mode:
        offset = offset + keyshift
    return offset, keyshift


def key_plan(song: dict, content: str, offset: int, use_sbp_key: bool = True,
             basekey_re=BASEKEY_RE):
    """Actual/display key + transposed content for one song.

    Actual key: {basekey:} if present else {key:}, aligned to the
    SongBook numeric key (unless use_sbp_key is False). Display key =
    actual transposed by offset. Returns a dict; on transpose failure
    text is the untransposed actual-key text, display falls back to
    actual, and transpose_error carries the exception.
    """
    src_match = KEY_RE.search(content)
    content_key = src_match.group(1).strip() if src_match else ""
    base_match = basekey_re.search(content)
    base_key = base_match.group(1).strip() if base_match else ""
    actual_src = base_key if base_key else content_key
    sbp_key_name = decode_sbp_key(song.get("key")) if use_sbp_key else None
    actual_whole = align_whole_key(actual_src, sbp_key_name) if sbp_key_name else actual_src
    result = {
        "content_key": content_key, "base_key": base_key,
        "sbp_key_name": sbp_key_name, "actual_whole": actual_whole,
        "display_whole": "", "text": content, "transpose_error": None,
    }
    if not actual_whole:
        return result
    display_whole = target_key_for_offset(actual_whole, offset) if offset else actual_whole
    text_actual = set_key_label(content, actual_whole)
    if offset:
        try:
            result["text"] = transpose_cho(text_actual, display_whole)
        except ValueError as e:
            result["text"] = text_actual
            result["transpose_error"] = e
            display_whole = actual_whole
    else:
        result["text"] = text_actual
    result["display_whole"] = display_whole
    return result

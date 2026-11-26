#!/usr/bin/env python3
"""Transpose a ChordPro (.cho) file to a new key — separate from the PDF converter.

Edwin's chordpro2pdf.py (v1) is NOT touched by this script. This transposer
only reads a .cho file and writes a NEW .cho file with transposed chords and
an updated {key:} label. The transposed .cho can then be fed to the existing
converter (convert.sh / convert_fit.sh) exactly as before.

Usage:
    transpose_cho.py input.cho TARGET_KEY [output.cho]

    TARGET_KEY may be a single key ("D", "Bb", "Em", "F#") or multiple keys
    delimited by ">" ("D>E"). The FIRST key is used to compute the
    transposition interval from the source file's first key; the WHOLE
    target string is written as the {key:} label in the output file.

    If output.cho is omitted, the output is written next to the input as
    <stem>_<TARGET>.cho with ">" -> "-" and "#" -> "s" (e.g. Yuan_D-E.cho).

Defaults (agreed design, 2026-11-25 — change here if Edwin prefers otherwise):
  - Source key = first {key: ...} in the file (same rule as chordpro2pdf.py);
    its first ">"-separated part is the source root.
  - Interval = target root pitch - source root pitch (mod 12). Minor suffix
    ("m") on a key is ignored for pitch; chords keep their own quality.
  - Every chord inside [...] is transposed: root and slash-bass, preserving
    suffixes (m, m7, 7, maj7, sus, dim, ...), barlines, spaces and dashes.
    Curly-brace chords inside brackets, e.g. [{Gm/Bb}], are transposed too.
  - Spelling follows the target key: flat keys (F, Bb, Eb, Ab, Db, Gb and
    Dm, Gm, Cm, Fm, Bbm, Ebm, Abm, or any target written with "b") use flats;
    all other targets use sharps.
  - Text outside [...] (lyrics, remarks, numbered notation) is untouched.
  - Every {key: ...} directive in the output is set to the target whole
    string, so no stale conflicting key remains. If the source has no key,
    the script errors out (interval cannot be computed).
  - If the interval is 0, chords are copied unchanged and only the key
    label is updated to the target string.
"""
import re
import sys
from pathlib import Path

SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
BASE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
FLAT_KEYS = {"F", "Bb", "Eb", "Ab", "Db", "Gb", "Dm", "Gm", "Cm", "Fm", "Bbm", "Ebm", "Abm"}

KEY_RE = re.compile(r"\{\s*key\s*:\s*([^}]*)\}", re.IGNORECASE)
# A chord root at a word boundary inside [...]: letter, optional accidental,
# then a suffix we must NOT consume as a new root. We transpose root (and an
# optional /bass root) and leave the suffix exactly as written.
CHORD_RE = re.compile(
    r"(?<![A-Za-z])([A-G])(#|b)?"
    r"(maj|min|m|dim|aug|sus|add)?"
    r"(\d*)"
    r"(?:/([A-G])(#|b)?)?"
    r"(?![a-z])"
)


def parse_key_root(key_str: str):
    """Return (root_name, pitch_class, is_minor) for a single key like 'Bb', 'F#m', 'Dm'."""
    s = key_str.strip()
    m = re.match(r"^([A-Ga-g])(#|b)?(m|min)?$", s)
    if not m:
        raise ValueError(f"Cannot parse key: {key_str!r}")
    letter = m.group(1).upper()
    acc = m.group(2) or ""
    pc = (BASE_PC[letter] + (1 if acc == "#" else -1 if acc == "b" else 0)) % 12
    return f"{letter}{acc}", pc, bool(m.group(3))


def first_key(key_str: str) -> str:
    return key_str.split(">")[0].strip()


def use_flats(target_first: str, target_root_name: str) -> bool:
    if "b" in target_root_name:
        return True
    if "#" in target_root_name:
        return False
    return target_first.strip() in FLAT_KEYS


def transpose_chord_match(m: re.Match, interval: int, names) -> str:
    letter, acc, quality, digits, bass_letter, bass_acc = m.groups()
    # Guard: a bare letter followed by lowercase letters that are not a known
    # quality (e.g. the "C" in "Coda" inside brackets) is handled by the
    # (?![a-z]) lookahead plus quality alternation above; single letters that
    # are really bar text like "OU" never match because O/U are not A-G roots
    # followed by a valid boundary in our files. Keep suffix verbatim.
    pc = (BASE_PC[letter] + (1 if acc == "#" else -1 if acc == "b" else 0) + interval) % 12
    out = names[pc] + (quality or "") + (digits or "")
    if bass_letter:
        bpc = (BASE_PC[bass_letter] + (1 if bass_acc == "#" else -1 if bass_acc == "b" else 0) + interval) % 12
        out += "/" + names[bpc]
    return out


def transpose_bracket_content(content: str, interval: int, names) -> str:
    if interval == 0:
        return content
    return CHORD_RE.sub(lambda m: transpose_chord_match(m, interval, names), content)


def transpose_cho(text: str, target_key: str) -> str:
    target_whole = ">".join(part.strip() for part in target_key.split(">"))
    target_first = first_key(target_whole)
    target_root, target_pc, _ = parse_key_root(target_first)

    src_match = KEY_RE.search(text)
    if not src_match or not src_match.group(1).strip():
        raise ValueError("Source .cho has no {key: ...} — cannot compute transposition interval.")
    source_whole = src_match.group(1).strip()
    source_first = first_key(source_whole)
    _, source_pc, _ = parse_key_root(source_first)

    interval = (target_pc - source_pc) % 12
    names = FLAT_NAMES if use_flats(target_first, target_root) else SHARP_NAMES

    # Transpose chords inside [...] only.
    def repl_bracket(m: re.Match) -> str:
        return "[" + transpose_bracket_content(m.group(1), interval, names) + "]"

    out = re.sub(r"\[([^\]]*)\]", repl_bracket, text)

    # Update every {key: ...} to the target whole string.
    out = KEY_RE.sub(lambda m: "{key: " + target_whole + "}", out)
    return out


def default_output_name(input_path: Path, target_key: str) -> Path:
    safe = target_key.strip().replace(">", "-").replace("#", "s").replace(" ", "")
    return input_path.with_name(f"{input_path.stem}_{safe}.cho")


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    input_path = Path(sys.argv[1])
    target_key = sys.argv[2]
    output_path = Path(sys.argv[3]) if len(sys.argv) > 3 else default_output_name(input_path, target_key)
    if not input_path.is_file():
        print(f"Input not found: {input_path}")
        return 2
    text = input_path.read_text(encoding="utf-8")
    try:
        out = transpose_cho(text, target_key)
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    output_path.write_text(out, encoding="utf-8")
    print(f"Transposed {input_path.name} -> {output_path} (target key: {target_key})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

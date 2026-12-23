#!/usr/bin/env python3
"""SongBook Pro (.sbp) set -> accessible plain text (lyrics + Nashville chords).

Built 2026-12-06 at Edwin's word ("Update spec. Update space, and build"),
implementing CHORDPRO_TO_TEXT_SPEC.md in this folder. Converts a SongBook
Pro set list into two .txt files per song that accessibility tools (screen
readers) can read for visually impaired people:

  <NN>_<song name>_lyrics.txt   Song: <name>, bare section headings,
                                 roadmap lines expanded in place,
                                 `*` passage printed under a `*` heading
  <NN>_<song name>_chords.txt   Song: <name>, Key: <play key>,
                                 Capo: <N> (only when non-zero),
                                 one Nashville-number chord line per
                                 lyric line, same headings/order

Key/chord logic reuses the proven sbp_to_pdf.py rules (copied here, not
imported, so this script does not need pypdf):
  - actual key = content `{basekey:}` if present else `{key:}`, aligned so
    its first part matches the .sbp song record's numeric `key`
    (modulation intervals preserved);
  - play key = actual key + set-entry `keyOfset`; stored chords are
    transposed by that offset only (transpose_cho.py);
  - set-entry capo is reported in the chords header; Nashville numbers
    are computed from the sounding-key chords (numbers are the same
    relative to shape chords, so no shape transposition is needed);
  - song-level KeyShift is ignored (verified 2026-11-25 not to be a
    display transposition).
Extraction is verbatim: the .cho files in input/sbp_<set name>/ are the
untouched SongBook content; quirks are reported in the run summary,
never silently fixed.

Usage:
    sbp_to_text.py <file.sbp> [--set NAME|INDEX] [--out DIR] [--work DIR]

Defaults:
  - Set: first set in the file (or all songs in file order if no sets).
  - Work folder: input/sbp_<set name>/ (verbatim .cho extraction).
  - Output: output/text_<set name>/ with the .txt files.
  - PDF-type songs (type 2) cannot be read as text: reported and skipped.
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from transpose_cho import parse_key_root  # noqa: E402
from sbp_common import (  # noqa: E402
    key_plan,
    load_sbp,
    plan_set,
    resolve_offset,
    safe_stem,
)

# --- Nashville conversion (spec §6.4) --------------------------------------
BASE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MAJOR_STEPS = [0, 2, 4, 5, 7, 9, 11]
MINOR_STEPS = [0, 2, 3, 5, 7, 8, 10]  # natural minor (unexercised in test set)
CHORD_TOKEN_RE = re.compile(r"^([A-G])(#|b)?(.*)$")


def root_pc(letter: str, acc: str) -> int:
    return (BASE_PC[letter] + (1 if acc == "#" else -1 if acc == "b" else 0)) % 12


class Nashville:
    def __init__(self, play_key_first: str):
        _, self.tonic_pc, self.is_minor = parse_key_root(play_key_first)
        steps = MINOR_STEPS if self.is_minor else MAJOR_STEPS
        self.deg_by_pc = {(self.tonic_pc + s) % 12: i + 1 for i, s in enumerate(steps)}

    def degree(self, pc: int):
        """Scale degree int, or '#n'/'bn' string for chromatic roots."""
        if pc in self.deg_by_pc:
            return self.deg_by_pc[pc]
        for dpc, deg in self.deg_by_pc.items():
            if (dpc + 1) % 12 == pc:
                return f"#{deg}"
        for dpc, deg in self.deg_by_pc.items():
            if (dpc - 1) % 12 == pc:
                return f"b{deg}"
        return "?"

    def convert(self, chord: str) -> str:
        chord = chord.strip().strip("{}").lstrip("|").strip()
        if chord in ("-", ""):
            return chord
        # slash chords: root chord only (spec §6.4 rule 1)
        chord = chord.split("/")[0].strip()
        m = CHORD_TOKEN_RE.match(chord)
        if not m:
            return chord
        letter, acc, suffix = m.group(1), m.group(2) or "", m.group(3) or ""
        pc = root_pc(letter, acc)
        # m7b5: lower root a semitone, remove 7b5 (spec §6.4 rule 6)
        if re.match(r"^m7\(?b5\)?", suffix):
            pc = (pc - 1) % 12
            suffix = "m"
        is_minor = suffix.startswith("m") and not suffix.startswith("maj")
        is_dim = suffix.startswith("dim") or suffix.startswith("°")
        # seventh extensions and sus are stripped (rules 2-3): every other
        # suffix (7, maj7, sus, add, ...) is ignored for display.
        d = self.degree(pc)
        if isinstance(d, int) and not self.is_minor and d in (2, 3, 6):
            out = str(d) if is_minor else f"{d}+"  # major: '+' (Edwin, 2026-12-07)
        else:
            # minor suffix: '-' (Edwin, 2026-12-07; was '-minor')
            out = f"{d}-" if is_minor else str(d)
        if is_dim:
            out += "dim"
        return out


# --- ChordPro parsing -------------------------------------------------------
SECTION_RE = re.compile(r"^\{\s*(?:c|comment)\s*:\s*(.*?)\s*\}\s*$", re.IGNORECASE)
TAG_RE = re.compile(r"^\{[^}]*\}\s*$")
ROADMAP_RE = re.compile(r"^\(\s*>\s*(.*?)\)\s*$")
FOOTER_RE = re.compile(r"^\(\s*(Last updated:.*?)\)\s*$", re.IGNORECASE)
BYLINE_RE = re.compile(r"^\(\s*(by\s+.*?)\)\s*$", re.IGNORECASE)
REPEAT_COUNT_RE = re.compile(r"\(\s*x\s*(\d+)\s*\)", re.IGNORECASE)
BRACKET_RE = re.compile(r"\[([^\]]*)\]")
BASEKEY_RE = re.compile(r"\{\s*basekey\s*:\s*([^}]*)\}", re.IGNORECASE)
TITLE_RE = re.compile(r"\{\s*title\s*:\s*([^}]*)\}", re.IGNORECASE)
# "Change Key" comment (Edwin, 2026-12-06): re-base Nashville numbers from
# that point. Target key may be named in the comment ("Change Key to Ab");
# otherwise the next part of the play-key string (G>Ab) is used.
KEYCHANGE_RE = re.compile(r"change\s*key", re.IGNORECASE)
KEYCHANGE_TARGET_RE = re.compile(r"change\s*key\s*(?:to|:)?\s*([A-G](?:#|b)?m?)\b", re.IGNORECASE)
KEYCHANGE_LINE_PREFIX = "\x00KEYCHANGE\x00"


def keychange_target(text: str):
    m = KEYCHANGE_TARGET_RE.search(text)
    return m.group(1) if m else None


def bracket_tokens(line: str, start: int = 0) -> list:
    """Chord tokens in [...] at/after `start`, barlines dropped, '-' kept."""
    tokens = []
    for m in BRACKET_RE.finditer(line, start):
        content = m.group(1).replace("|", " ").strip()
        if not content:
            continue
        tokens.extend(content.split())
    return tokens


def bracket_bars(line: str, start: int = 0) -> list:
    """Chord tokens grouped by bar (Edwin, 2026-12-06).

    A `|` inside [...] starts a new bar; a bracket without a leading
    `|` continues the current bar. '-' hold tokens are removed, and
    bars left empty (leading/trailing `|`, dash-only bars) are dropped.
    """
    bars = []
    current = []
    for m in BRACKET_RE.finditer(line, start):
        parts = m.group(1).split("|")
        for i, part in enumerate(parts):
            if i > 0:
                bars.append(current)
                current = []
            current.extend(t for t in part.split() if t != "-")
    bars.append(current)
    return [b for b in bars if b]


def format_bars(bars, nash) -> str:
    """Bars -> 'ab, cd' (braille input, Edwin, 2026-12-07: no space
    within a bar, ',' between bars)."""
    return ", ".join("".join(nash.convert(t) for t in bar) for bar in bars)


def lyric_text(line: str, start: int = 0) -> str:
    """Line with [...] chords removed (from `start`), '*' marker removed."""
    text = BRACKET_RE.sub("", line[start:])
    text = text.replace("* ", "", 1) if "* " in text else text.replace("*", "", 1) if text.lstrip().startswith("*") else text
    return text.rstrip()


def parse_song(text: str):
    """Split performance .cho text into ordered blocks.

    Returns (blocks, footer_lines, star_passage, notes) where blocks is a
    list of ("section", name, [raw lines]) and ("roadmap", [tokens]).
    star_passage is (lyric_lines, chord_token_lines) for the `*` passage,
    or None. Raw section lines keep brackets; blank lines kept as "".
    """
    blocks = []
    footer = []
    byline = None
    notes = []
    current = None  # [name, lines]

    def flush():
        nonlocal current
        if current is not None:
            blocks.append(("section", current[0], current[1]))
            current = None

    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        m = SECTION_RE.match(stripped)
        if m:
            flush()
            sec_name = m.group(1).strip()
            if KEYCHANGE_RE.search(sec_name):
                blocks.append(("keychange", keychange_target(sec_name)))
                continue
            current = [sec_name, []]
            continue
        if stripped.startswith("(") and stripped.endswith(")") and KEYCHANGE_RE.search(stripped):
            target = keychange_target(stripped)
            if current is not None:
                current[1].append(KEYCHANGE_LINE_PREFIX + (target or ""))
            else:
                blocks.append(("keychange", target))
            continue
        m = ROADMAP_RE.match(stripped)
        if m:
            flush()
            tokens = [t.strip() for t in m.group(1).split(">") if t.strip()]
            blocks.append(("roadmap", tokens))
            continue
        m = FOOTER_RE.match(stripped)
        if m:
            footer.append(m.group(1).strip())
            continue
        m = BYLINE_RE.match(stripped)
        if m:
            byline = m.group(1).strip()
            continue
        if TAG_RE.match(stripped):
            continue
        if current is None:
            if stripped:
                notes.append(f"text before first section ignored: {stripped!r}")
            continue
        current[1].append(line)
    flush()
    # trim trailing blank lines of each section
    for b in blocks:
        if b[0] == "section":
            while b[2] and not b[2][-1].strip():
                b[2].pop()
    if footer and byline:
        footer = [footer[0] + " " + byline] + footer[1:]
    elif byline:
        footer.append(byline)

    # `*` passage: from the first `*` marker (outside brackets) to the end
    # of its section (spec §4.5).
    star = None
    for b in blocks:
        if b[0] != "section":
            continue
        for i, line in enumerate(b[2]):
            no_brackets = BRACKET_RE.sub(lambda m: " " * len(m.group(0)), line)
            pos = no_brackets.find("*")
            if pos >= 0:
                star = (b, i, pos)
                break
        if star:
            break
    return blocks, footer, star, notes


def section_lyrics(lines):
    """Lyric lines for a section (chords removed, blank lines removed).

    A `(xN)` repeat count becomes a `Loop...` line after the line it
    annotates (Edwin, 2026-12-06) — including chord-only lines, where
    `Loop...` is the section's only lyric-file content.
    """
    out = []
    for line in lines:
        if line.startswith(KEYCHANGE_LINE_PREFIX) or not line.strip():
            continue
        text = lyric_text(line)
        has_loop = bool(REPEAT_COUNT_RE.search(BRACKET_RE.sub("", line)))
        if text.strip() and not REPEAT_COUNT_RE.fullmatch(text.strip()):
            out.append(text.lstrip())
        if has_loop:
            out.append("Loop...")
    return out


def line_bases(lines, state, nash_cache):
    """Nashville base for each line, advancing `state` at key-change lines.

    state: {"key": current base key, "parts": play-key parts, "notes": []}.
    A key-change line uses its named target key, else the next part of
    the play-key string, else keeps the current base (noted).
    """
    bases = []
    for line in lines:
        if line.startswith(KEYCHANGE_LINE_PREFIX):
            advance_key(state, line[len(KEYCHANGE_LINE_PREFIX):] or None)
        bases.append(nash_cache(state["key"]))
    return bases


def advance_key(state, target):
    if target:
        state["key"] = target
        return
    parts = state["parts"]
    try:
        idx = parts.index(state["key"])
    except ValueError:
        idx = -1
    if 0 <= idx < len(parts) - 1:
        state["key"] = parts[idx + 1]
    else:
        state["notes"].append("Change Key comment with no target key and no next play-key part; numbers not re-based")


def section_chords(lines, bases):
    """Nashville chord lines for a section (blank lines removed).

    A `(xN)` repeat count becomes a `Loop...` line after the chord line
    (Edwin, 2026-12-06).
    """
    out = []
    for line, nash in zip(lines, bases):
        if line.startswith(KEYCHANGE_LINE_PREFIX) or not line.strip():
            continue
        bars = bracket_bars(line)
        if not bars:
            continue
        out.append(format_bars(bars, nash))
        if REPEAT_COUNT_RE.search(BRACKET_RE.sub("", line)):
            out.append("Loop...")
    return out


def star_lines(star, bases):
    """(lyric_lines, chord_lines) for the `*` passage."""
    section_block, idx, pos = star
    lines = section_block[2]
    first = lines[idx]
    lyrics = [lyric_text(first, pos + 1).lstrip()]
    chords = [format_bars(bracket_bars(first, pos + 1), bases[idx])]
    if REPEAT_COUNT_RE.search(BRACKET_RE.sub("", first)):
        lyrics.append("Loop...")
        chords.append("Loop...")
    for line, nash in zip(lines[idx + 1:], bases[idx + 1:]):
        if line.startswith(KEYCHANGE_LINE_PREFIX) or not line.strip():
            continue
        text = lyric_text(line)
        if text.strip() and not REPEAT_COUNT_RE.fullmatch(text.strip()):
            lyrics.append(text.lstrip())
        bars = bracket_bars(line)
        if bars:
            chords.append(format_bars(bars, nash))
        if REPEAT_COUNT_RE.search(BRACKET_RE.sub("", line)):
            lyrics.append("Loop...")
            chords.append("Loop...")
    lyrics = [l for l in lyrics if l != ""]
    chords = [c for c in chords if c != ""]
    return lyrics, chords


def render_song(name, blocks, footer, star, play_key, capo, video_url=""):
    """Return (lyrics_text, chords_text, notes)."""
    notes = []
    sections = {}
    for b in blocks:
        if b[0] == "section":
            sections.setdefault(b[1], b)  # exact-name matching (Edwin, 2026-12-06)

    key_parts = [p.strip() for p in play_key.split(">") if p.strip()]
    state = {"key": key_parts[0] if key_parts else "", "parts": key_parts, "notes": notes}
    cache = {}

    def nash_cache(key):
        if key not in cache:
            cache[key] = Nashville(key)
        return cache[key]

    # Compute each section's chord lines once, in source order, so a
    # "Change Key" comment re-bases numbers from that point (roadmap
    # repeats reuse the section's own bases).
    section_chd = {}
    section_bases = {}
    for b in blocks:
        if b[0] == "keychange":
            advance_key(state, b[1])
        elif b[0] == "section":
            bases = line_bases(b[2], state, nash_cache)
            section_bases[id(b)] = bases
            section_chd[id(b)] = section_chords(b[2], bases)

    star_lyr, star_chd = ([], [])
    if star:
        star_lyr, star_chd = star_lines(star, section_bases[id(star[0])])

    lyr_blocks = []  # (heading, [lines])
    chd_blocks = []
    for b in blocks:
        if b[0] == "section":
            lyr_blocks.append((b[1], section_lyrics(b[2])))
            chd_blocks.append((b[1], section_chd[id(b)]))
        elif b[0] == "roadmap":
            for token in b[1]:
                if token == "*":
                    if star:
                        # Edwin, 2026-12-06: heading is '*' itself, not 'Repeat'
                        lyr_blocks.append(("*", star_lyr))
                        chd_blocks.append(("*", star_chd))
                    else:
                        notes.append("roadmap '*' but no '*' marker found in song")
                    continue
                target = sections.get(token)
                if target is None:
                    notes.append(f"roadmap token {token!r} has no matching section")
                    continue
                # Braille (Edwin, 2026-12-07): roadmap-repeated sections
                # print a single 'Repeat <section>.' line in both files
                # (no heading, no content); '*' keeps its content.
                lyr_blocks.append((f"Repeat {target[1]}.", []))
                chd_blocks.append((f"Repeat {target[1]}.", []))

    def assemble(header_lines, blks):
        out = list(header_lines)
        for heading, lines in blks:
            out.append("")
            out.append(heading)
            out.extend(lines)
        # Video link moved to the index file (Edwin, 2026-12-06) — the
        # lyrics/chords files no longer carry a Video line.
        if footer:
            out.append("")
            out.extend(footer)
        return "\n".join(out) + "\n"

    lyrics = assemble([f"Song: {name}"], lyr_blocks)
    chd_header = [f"Song: {name}", f"Key: {play_key}"]
    if capo:
        chd_header.append(f"Capo: {capo}")
    chords = assemble(chd_header, chd_blocks)
    return lyrics, chords, notes


def shorten_youtube(url: str) -> str:
    """youtube.com/watch?v=ID -> https://youtu.be/ID (Edwin, 2026-12-06).

    Other query params (e.g. t=90) are kept after the short form;
    non-YouTube URLs pass through unchanged."""
    m = re.match(r"https?://(?:www\.|m\.)?youtube\.com/watch\?(.+)$", url, re.IGNORECASE)
    if not m:
        return url
    params = [p for p in m.group(1).split("&") if p]
    vid = ""
    rest = []
    for p in params:
        if p.startswith("v=") and not vid:
            vid = p[2:]
        else:
            rest.append(p)
    if not vid:
        return url
    short = f"https://youtu.be/{vid}"
    if rest:
        short += "?" + "&".join(rest)
    return short


def song_video_url(song) -> str:
    """Record Url first, then content {url:} tag (Edwin, 2026-12-06)."""
    url = (song.get("Url") or "").strip()
    if not url:
        m = re.search(r"\{\s*url\s*:\s*([^}]*)\}", song.get("content", ""), re.IGNORECASE)
        url = m.group(1).strip() if m else ""
    return url


def song_display_name(song) -> str:
    m = TITLE_RE.search(song.get("content", ""))
    return (m.group(1).strip() if m else "") or song.get("name") or f"Song {song.get('Id')}"


# --- main -------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description="SongBook Pro set -> accessible text (lyrics + Nashville chords)")
    ap.add_argument("sbp", help="Path to the .sbp / .sbpbackup file")
    ap.add_argument("--set", dest="set_sel", default=None, help="Set name or 0-based index (default: first set)")
    ap.add_argument("--song", type=int, default=None, help="Convert only this song (1-based position in the set)")
    ap.add_argument("--only", choices=["lyrics", "chords"], default=None, help="Generate only the lyrics or only the chords file(s)")
    ap.add_argument("--out", default=None, help="Output folder for .txt files (default output/text_<set name>/)")
    ap.add_argument("--work", default=None, help="Work folder for extracted .cho files (default input/sbp_<set name>/)")
    args = ap.parse_args()

    sbp_path = Path(args.sbp)
    if not sbp_path.is_file():
        print(f"Input not found: {sbp_path}")
        return 2

    data = load_sbp(sbp_path)
    # Text path does not honour KeyShift (undecided; see sbp_common).
    set_name, plan, _in_set_mode, plan_error = plan_set(
        data, args.set_sel, sbp_path.stem, honour_keyshift_no_set=False)
    if plan_error:
        print(plan_error)
        return 2

    if not plan:
        print("No songs to convert.")
        return 1

    work = Path(args.work) if args.work else HERE / "input" / f"sbp_{safe_stem(set_name)}"
    work.mkdir(parents=True, exist_ok=True)
    out_dir = Path(args.out) if args.out else HERE / "output" / f"text_{safe_stem(set_name)}"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Set: {set_name} — {len(plan)} song(s) -> {out_dir}")
    for idx, (song, offset, capo) in enumerate(plan, start=1):
        if args.song is not None and idx != args.song:
            continue
        name = song.get("name") or f"Song {song.get('Id')}"
        stem = f"{idx:02d}_{safe_stem(name)}"
        content = song.get("content", "")

        if song.get("type") == 2 or content.strip().lower().endswith(".pdf"):
            print(f"  {idx}. {name} — PDF song, cannot extract text — skipped")
            continue

        (work / f"{stem}.cho").write_text(content, encoding="utf-8")  # verbatim

        notes = []
        offset, keyshift = resolve_offset(song, offset, _in_set_mode,
                                          honour_keyshift=False)
        if keyshift:
            notes.append(f"KeyShift {keyshift:+d} ignored (not a display transposition)")

        kp = key_plan(song, content, offset, basekey_re=BASEKEY_RE)
        if not kp["sbp_key_name"]:
            notes.append("no SongBook numeric key; using content key")
        play_key = kp["display_whole"]
        perf_text = kp["text"]
        if kp["transpose_error"] is not None:
            notes.append(f"could not transpose ({kp['transpose_error']}); chords untransposed")
        elif not kp["actual_whole"]:
            notes.append("no key known; Nashville numbers may be wrong")

        title_m = TITLE_RE.search(content)
        display_name = (title_m.group(1).strip() if title_m else "") or name

        # Video URL (Edwin, 2026-12-06): SongBook record Url first, then
        # content {url:} tag; printed in the index file after the song
        # name (short youtu.be form). No URL -> no link in the index.
        video_url = (song.get("Url") or "").strip()
        url_m = re.search(r"\{\s*url\s*:\s*([^}]*)\}", content, re.IGNORECASE)
        content_url = url_m.group(1).strip() if url_m else ""
        if video_url and content_url and video_url != content_url:
            notes.append(f"record Url and content {{url:}} differ; using record Url")
        if not video_url:
            video_url = content_url

        blocks, footer, star, parse_notes = parse_song(perf_text)
        notes.extend(parse_notes)
        try:
            if play_key:
                Nashville(play_key.split(">")[0].strip())  # validate only
            else:
                raise ValueError("no play key")
        except ValueError:
            print(f"  {idx}. {name} — skipped (no usable key)")
            continue

        lyrics, chords, render_notes = render_song(display_name, blocks, footer, star, play_key, capo, video_url)
        notes.extend(render_notes)
        if args.only != "chords":
            (out_dir / f"{stem}_lyrics.txt").write_text(lyrics, encoding="utf-8")
        if args.only != "lyrics":
            (out_dir / f"{stem}_chords.txt").write_text(chords, encoding="utf-8")
        note_str = (" — " + "; ".join(notes)) if notes else ""
        made = [f"{stem}_lyrics.txt"] if args.only != "chords" else []
        if args.only != "lyrics":
            made.append(f"{stem}_chords.txt")
        print(f"  {idx}. {name} — Key {play_key or '(blank)'}, offset {offset:+d}"
              f"{f', capo {capo}' if capo else ''} -> {', '.join(made)}{note_str}")

    # Index file (Edwin, 2026-12-06): set name, then numbered songs in
    # set order: name, subtitle (SongBook subTitle, else {subtitle:}),
    # then the video link in [square brackets] (short youtu.be form).
    # Always covers the whole set, even on --song/--only runs.
    index_lines = [set_name.strip(), ""]
    for idx, (song, _offset, _capo) in enumerate(plan, start=1):
        line = f"{idx}. {song_display_name(song)}"
        subtitle = (song.get("subTitle") or "").strip()
        if not subtitle:
            sm = re.search(r"\{\s*subtitle\s*:\s*([^}]*)\}", song.get("content", ""), re.IGNORECASE)
            subtitle = sm.group(1).strip() if sm else ""
        if subtitle:
            line += f" {subtitle}"
        url = shorten_youtube(song_video_url(song))
        if url:
            line += f" [{url}]"
        index_lines.append(line)
    (out_dir / "00_index.txt").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    print(f"  Index -> 00_index.txt ({len(plan)} song(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

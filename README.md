# chordpro2pdf

Convert ChordPro (`.cho`) lead sheets to print-ready PDFs, with a
fit-to-one-page mode, a chord transposer, and a SongBook Pro (`.sbp`)
set converter that merges a whole set into one PDF.

Latest: v4.0 (`chordpro2pdf_v4_0.py`) — output modes: normal,
equal chord spacing (equal-width bars, chord strip above the lyric,
1-column), and lyrics-only (large type, first-beat bar marks,
bar counts for chord-only sections). Fit-to-one-page is an input
parameter (`--fit`/`--no-fit`) applying to all PDF modes. Embedded
PDF songs in a set are included as-is in normal/equal modes and
skipped in lyrics-only mode. Shared set/text logic lives in
`sbp_common.py`; `sbp_to_text.py` produces accessibility plain-text
lyrics/chords files. v3.9 added ASCPu numbered-notation
melody segments render as drawn printed jianpu (centred/stacked
octave dots, joined underlines, tie arcs, triplet marks as vector
graphics). The set converter now honours SongBook `KeyShift` by
default. v4.0 is the default converter (v3.8 kept as fallback). v3.8 added measured
vertical spacing (distributes leftover page height across
inter-line spacers, cap +6pt each), horizontal character spacing
(+1.5pt, 1-column only, when the widest line uses under 70% of the
width), `{basekey:}` support in the set converter, and the `詞/曲`
credit label. v3.7
added fixed extra line spacing inside section boxes. v3.6 added
angle-bracket italics, section-reference pills in remarks, capo
(with shape-key chord transposition), original-key display, and
year after the title.

## Requirements

- Python 3 with `reportlab` and `pypdf`
  (`pip install reportlab pypdf`)
- Noto Sans TC fonts — `NotoSansTC-Regular.ttf` and
  `NotoSansTC-Bold.ttf` (free from Google Fonts) placed next to the
  scripts. Without them, CJK lyrics render as blocks.
- Optional, for `chordpro2pdf_v3_4.py` jianpu rendering only:
  `pip install uharfbuzz`, plus the JianpuASCII font
  (`JianpuASCII.ttf`, OFL-licensed, from
  github.com/RobertWinslow/jianpu-ascii-font) placed next to the
  scripts. Without them, v3.4 falls back to plain rendering with a
  warning.

## Scripts

| Script | Purpose |
|---|---|
| `chordpro2pdf_v3_6.py` | Newest converter: credits-line language/combined-credit rules, tighter header gap. |
| `chordpro2pdf_v3_4.py` | Current converter (default): JianpuASCII jianpu (numbered notation) rendering. |
| `chordpro2pdf_v3_1.py` | Previous converter version, kept as fallback. |
| `chordpro2pdf_v3.py` | Previous converter version, kept as fallback. |
| `chordpro2pdf_v2.py` | Previous converter version, kept as fallback. |
| `chordpro2pdf.py` / `chordpro2pdf_v1.py` | Original v1 converter, preserved unchanged. |
| `fit1page.py` (+ `convert_fit.sh`) | Fit a song to exactly one page, scaling fonts; tries larger sizes first so short songs fill the page. |
| `sbp_to_pdf.py` (+ `sbp_convert.sh`) | Convert a SongBook Pro `.sbp` set to one combined PDF. |
| `transpose_cho.py` | Transpose the chords in a `.cho` file to a target key. |
| `convert.sh` | Convenience wrapper (`CHORDPRO_CONVERTER` env var selects the converter). |
| `theme.json` | Colours for section boxes, chords, headers, etc. (`theme_christmas.json` / `theme_default.json` are alternate palettes). |

## Usage

```sh
# Single song (1, 2, or auto columns; default auto)
python chordpro2pdf_v3_1.py song.cho [1|2|auto]

# Fit to one page
./convert_fit.sh song.cho [1|2|auto]

# Transpose (target may be e.g. D, Bb, Em, or a modulation label like D>E)
python transpose_cho.py song.cho TARGET_KEY [output.cho]

# SongBook Pro set -> combined PDF
./sbp_convert.sh set.sbp [--cols 1|2|auto] [--no-fit] [--set NAME|INDEX]
```

## Notes

- Sections are introduced by `{c: Section Name}` or formal ChordPro
  directives (`{start_of_verse: Verse 1}`, `{start_of_chorus}`,
  `{soc}`/`{sov}`/`{sob}`, ...); other `{...}` lines are treated as
  metadata or skipped. A file with no sections reports an error.
- The subtitle line shows the artist name followed by
  `(Lyricist: ... / Composer: ...)` when those credits exist; long
  subtitles wrap, and Key / BPM / Time stays bottom-aligned beside
  them (or beside the title when there is no subtitle).
- A line entirely in `(parentheses)` becomes an italic remark after
  the section box. A trailing `(Last updated: ...)` remark (with an
  optional `(by ...)` line) is moved to the header instead.
- Header values (Key / BPM / Time) prefer SongBook Pro data when
  converting from `.sbp`, then the ChordPro tags; a missing value
  omits its label.
- In `.sbp` files, a song record's numeric `key` defines the actual
  key of the stored chords; the content `{key:}` may hold the
  original key. Set entries' `keyOfset` is applied as a transposition.
- The converter writes output next to its input — copy inputs into a
  working folder (e.g. `input/`) before running.
- v3.4 renders jianpu (numbered notation) lyric segments with the
  JianpuASCII font and HarfBuzz shaping: octave dots centred,
  double-octave dots stacked, underlines joined. Segments in the
  compact token format (e.g. `2'1'`, one token per beat) are
  translated to JianpuASCII syntax at render time; segments already
  in JianpuASCII syntax (e.g. `2'/1'/`) are used as-is. Shaped
  widths keep chords aligned over the melody. Tradeoffs: jianpu
  text extracts as private-use glyphs, segments run ~15–20% wider,
  and triplets get underlines without a bracket mark.

## Version history

- **v1** — original converter: 1/2 columns, folder mode, fixed colours.
- **v2** — SongBook-first header values with label omission, auto
  columns (fits-in-one-column trigger), folder mode removed, colours
  externalised to `theme.json`.
- **v3** — balanced columns, section-matched header colours, larger
  chords/headers, rounded bordered boxes, title spacing, dedicated
  Bridge colour, "Last updated" header line, `>` in comments rendered
  as ▶, fill-the-page scaling with line-overflow protection.
- **v3.1** — dynamic header height (long titles/subtitles wrap
  instead of clipping), formal ChordPro section directives, clear
  error when no sections are found, `>` inside `<...>` comment
  brackets kept literal, header right cell widens so Key/BPM/Time
  never folds, subtitle format "Name (Lyricist: .. / Composer: ..)"
  with bottom-justified Key/BPM/Time.
- **v3.4** — jianpu segments rendered via the JianpuASCII font +
  HarfBuzz shaping (`uharfbuzz`), token-format segments translated
  at render time, shaped widths for chord alignment, graceful
  fallback when the font or `uharfbuzz` is missing; `fit1page.py`
  copies the extra fonts into its temp dir.
- **v3.5** — credits line: same lyricist/composer collapses to one
  combined credit; Chinese credit labels (詞/曲) when the title or
  artist contains Chinese characters; tighter gap under the header
  rule.
- **v3.7** — fixed extra line spacing inside section boxes (lyric
  leading 16.5 → 19.5, inter-line spacer 2 → 5).
- **v3.8** — measured vertical spacing (leftover page height
  distributed across inter-line spacers, cap +6pt each, replacing
  the v3.7 fixed bump); horizontal character spacing (+1.5pt,
  1-column only, when the widest line uses under 70% of the column
  width); `{basekey:}` support in the set converter (actual key is
  `{basekey:}` if present, else `{key:}`); `詞/曲` credit label.
- **v3.9** — ASCPu melody segments (strict grid, one token = one
  beat, `0` rest, `-` continuation) render drawn: centred/stacked
  octave dots, joined underlines, one wide tie arc per dash run
  (crossing barlines), triplet `3`; curly `’` counts as `'`.
  Set converter honours SongBook `KeyShift` by default
  (`--ignore-keyshift` opts out). Not yet the default.

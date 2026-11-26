# ChordPro Converter (chat-only)

Chosen by Edwin on 2026-11-20 in the ChordPro Converter side chat: chat-only route, using his exact Python script — NOT a Space port.
Script received 2026-11-20: `chordpro2pdf.py` (original upload in `~/workspace/user/files/chordpro2pdf.py`).

## Flow
1. Edwin drops a `.cho` file in the ChordPro Converter side chat.
2. Muse runs the script here (via `convert.sh`, see below).
3. Muse returns the generated PDF(s) as attachments in the same side chat.

## How the script works (verified 2026-11-20)
- Single file: `python chordpro2pdf.py song.cho [1|2]` — default 2 columns.
  Output sits next to the input: `<name>_1col_lead_sheet.pdf` or `<name>_2col_lead_sheet.pdf`.
- Folder (or a name with no extension): generates BOTH `<name>_1col.pdf` and
  `<name>_2col.pdf` for every `.cho` in the folder, plus `combined_lead_sheets.pdf` (via pypdf).
- Only sections introduced by `{c: Section Name}` are rendered; other `{...}` lines are skipped.
  Metadata used in the header: title, artist, lyricist, composer, key, tempo, time.
  Lines that are entirely `(in parentheses)` become italic remarks outside the section box.
  Section colours: Chorus = cream/yellow, Verse = light blue, Intro/Transition = grey, other = light green.
- Dependencies: `reportlab`, `pypdf` — installed in `.venv/` here (reportlab 5.1.0, pypdf 7.1.1, 2026-11-20).

## Fonts — critical quirk
- The script looks for `NotoSansTC-Regular.ttf` and `NotoSansTC-Bold.ttf` by bare filename
  (`os.path.expanduser("NotoSansTC-Regular.ttf")` does not add `~/`), so they must be in the
  **current working directory** when it runs, or Chinese lyrics render as ■ blocks (Helvetica fallback).
- Fonts were NOT on this machine; downloaded official Noto Sans TC Regular (400) and Bold (700)
  TTFs from Google Fonts (fonts.gstatic.com, v40) on 2026-11-20 and placed in this folder
  (and copies in `~/`). Always run via `convert.sh`, which `cd`s here first.
- If Edwin has his own exact font files, swap them in — his may differ slightly.

## Test verification (2026-11-20)
- Sample `input/sample-test.cho` (Amazing Grace + a Chinese line 奇異恩典 何等甘甜):
  1-col, 2-col, and folder/combined modes all succeeded; 1 page, Letter.
  Chinese extracted and rendered correctly after fonts were installed (was ■■ before).
  Preview image: `output/sample-test-preview.png`; sample PDF: `output/sample-test_2col_lead_sheet.pdf`.

## Fit-to-1-page mode (on demand, added 2026-11-20)
- Edwin's ask: keep the original script untouched, but offer a "fit to 1 page" mode.
- Run: `./convert_fit.sh /abs/path/song.cho [1|2]` (default 2 cols), implemented by `fit1page.py`.
- How: the wrapper never edits `chordpro2pdf.py`. It copies the `.cho` + fonts to a temp dir,
  generates scaled copies of the script (all fontSize/leading values and the lyric-size
  assignments multiplied by a factor), starting at 1.00 and stepping down 0.03 to a floor of
  0.70, and keeps the first attempt that yields exactly 1 page.
- Output: `output/<stem>_<cols>col_1page.pdf`. If even the floor can't fit it, the smallest
  attempt is saved as `output/<stem>_<cols>col_fit.pdf` and its page count is reported.
- Verified on `Shall_We_Talk.cho` (2 cols): unscaled output is 2 pages (only the Outro spills);
  the wrapper found factor 0.88 → 1 page, all 10 sections present.
- Caution learned 2026-11-20: the original script writes output NEXT TO the input file, so
  running it on a file in `~/workspace/user/files/` overwrites a same-named PDF there. Copy
  inputs into `input/` (or a temp dir) before running, never run in place on an upload Edwin
  may want to keep.

## Why not a Space
A Space does not notify Muse and cannot run the Python script or push a PDF back into chat. Chat-only keeps output faithful to the original script.

## Original script preservation (Edwin's rule, confirmed 2026-11-25)
- `chordpro2pdf.py` is Edwin's original — never edit or overwrite it in place.
- Two identical copies exist: `~/workspace/user/files/chordpro2pdf.py` (his upload) and
  `~/workspace/chordpro-converter/chordpro2pdf.py` (working copy, md5-verified identical 2026-11-25).
- Any rewrite goes in a NEW file (e.g. `chordpro2pdf_v2.py`), is tested side-by-side against
  the original on known songs, and only becomes the default with Edwin's explicit approval.
  Reverting = point `convert.sh` back at the original; the original is always recoverable.
- The fit-to-1-page wrapper already follows this: it only ever runs scaled copies in a temp dir.

## Version naming (locked in by Edwin, 2026-11-25)
- **v1** = Edwin's original script. Canonical file: `chordpro2pdf.py`, with an identical
  archived copy `chordpro2pdf_v1.py` (created 2026-11-25, md5-identical). Never edited.
- **v2, v3, ...** = future rewrites, each in its own file (`chordpro2pdf_v2.py`, etc.).
  A new version only becomes the default with Edwin's explicit approval after side-by-side testing.
- As of 2026-11-25 there is **no v2 yet** — every conversion so far, including fit-to-1-page
  mode, has run v1 untouched. `fit1page.py` is a wrapper around v1, not a script version.

## Transposer script (separate from converter, added 2026-11-25)
- Edwin's decision 2026-11-25: instead of rewriting the converter as v2, keep
  `chordpro2pdf.py` (v1) as-is and add a SEPARATE transposer: `transpose_cho.py`.
- Usage: `transpose_cho.py input.cho TARGET_KEY [output.cho]` — TARGET may be
  "D", "Bb", "Em", "D>E", etc. First ">" part sets the interval from the source
  file's first {key:}; the whole target string becomes the output {key:} label.
- Default output: `<stem>_<TARGET>.cho` next to the input (">"->"-", "#"->"s").
- Chords inside [...] are transposed (root + slash bass, suffixes preserved,
  barlines/dashes preserved, curly-brace chords inside brackets transposed);
  text outside brackets is untouched. Spelling follows the target key
  (flat keys -> flats, otherwise sharps). Every {key:} in the output is updated.
- Verified 2026-11-25: transposing the original 願 (G>A) to D>E reproduces
  Edwin's manually transposed D>E version chord-for-chord (chord lines identical);
  same-key transposition leaves chords unchanged; flat (Bb->Eb) and sharp
  (Bb->D) spellings, minor (Dm->Em), curly chords and bar chords all correct.
  End-to-end: transposed .cho -> convert_fit.sh -> 1-page PDF works.
- v1 converter remains untouched (md5-verified). No v2 converter exists.
- Defaults APPROVED by Edwin 2026-11-25, including updating every {key:} in the output.
  Standing chat workflow: Edwin drops a .cho + target key (+ columns / fit-to-1-page),
  Muse runs transpose_cho.py first, then the existing v1 converter on the transposed file,
  and returns the PDF in this chat (plus the transposed .cho on request).

## SongBook Pro (.sbp) set -> combined PDF — sbp_to_pdf.py (added 2026-11-25)
- Edwin asked for a script to automate the manual P-Mall run; he fixes songs
  himself in SongBook Pro, so extraction is verbatim (no header "fixes").
- Usage: `./sbp_convert.sh <file.sbp> [--cols 1|2] [--no-fit] [--set NAME|INDEX] [--out PATH] [--work DIR]`
- What it does: opens the .sbp ZIP, reads dataFile.txt (version line + JSON
  songs/sets), picks a set (default first; all songs if no sets), sorts by
  Order, extracts each song's ChordPro content to input/sbp_<set>/NN_<name>.cho,
  transposes by the set entry's keyOfset via transpose_cho.py (multi-key
  G>A +7 -> D>E; blank/missing key + offset = warning, converted untransposed),
  converts each song (default 2-col fit-to-1-page via fit1page.py; --no-fit
  uses v1 as-is), and merges the PDFs in set order with pypdf to
  output/<set>_set_<cols>col_1page.pdf. Capo is reported, not applied.
- chordpro2pdf.py (v1) untouched. Verified 2026-11-25 on
  2026-12-12_P-Mall__2026-12-12.sbp: script output text-identical page-by-page
  to the manual combined PDF (4 pages); --no-fit --cols 1 also tested (8 pages).
- Chat flow: Edwin drops a .sbp in this chat -> run sbp_convert.sh -> return
  the combined PDF here.
- Key-display rule (Edwin, 2026-11-25): content {key:} may be the ORIGINAL key
  (Go Tell: {key: A}, chords dropped to G) and stays verbatim in extracted .cho
  files; the .sbp song record's numeric `key` defines the ACTUAL key of the
  stored chords (10=G, 3=C in the P-Mall file — chromatic from A, verified
  against that file). sbp_to_pdf.py rewrites ONLY the for_pdf copy's {key:}
  label to actual key (+ set keyOfset for display; chords transposed by the
  offset only), so PDFs show G / C / D>E / C for the P-Mall set. Converter v1
  untouched. Accidental spellings + minor range (12-23) not yet verified
  against a SongBook file; --no-sbp-key reverts to content-{key:}-only display.
- MNW Dinner .sbp (2026-11-25): minor decode VERIFIED — 18=Cm (紗籠女郎,
  content Cm; set +7 -> Gm in PDF), 22=Em (情迷Milano content Em, set +5 ->
  Am; 再共舞 content Gm original, chords Em actual). Also 0=A, 5=D, 8=F
  verified. Script fixes from this file: JSON parsed with strict=False
  (SongBook writes raw newlines in strings); PDF-type songs (type 2,
  content = pdf filename, key -1) included as-is in set order (情迷milano
  Kenty arrangement PDF, 1 page). OPEN: 愛在陽光空氣中 has KeyShift=9
  (key F) — ignored in set mode by default, flagged in summary;
  --apply-keyshift adds it (would display D). Awaiting Edwin's word on
  whether SongBook shows that song in F or D.
- KeyShift RESOLVED (Edwin, 2026-11-25): 愛在陽光空氣中 shows F as both
  played key and original key in SongBook despite KeyShift=9, so KeyShift
  is NOT a display transposition. Script ignores it by default in all modes
  (flagged in summary); --apply-keyshift retained as opt-in override only.
  MNW Dinner PDF already correct in F — no regeneration needed.

## Converter v2 (built 2026-11-25, Edwin approved the spec; NOT yet default)
File: `chordpro2pdf_v2.py` (+ `theme.json`). v1 (`chordpro2pdf.py`, MD5
a26c0ed863b527c2802fcb08bd05aa44) untouched. Wrappers still default to v1;
v2 becomes default only with Edwin's approval.
- Fix 1: header Key/BPM/Time shown only when a value exists (label omitted);
  BPM = clean number (no-number tempo tag = missing). sbp_to_pdf.py now
  chooses BPM/Time SongBook-first (TempoInt/timeSig > content tag > missing;
  TempoInt 0 / timeSig '' = missing; mismatch -> SongBook wins, e.g. 60 over
  120) and writes them into the for_pdf copy only. Summary prints source.
- Fix 2: auto columns (Option A, in v2): measure total height at 2-col
  width; fits one frame -> 1-col full width, else 2-col. Only trigger =
  fits-in-one-column. CLI: [1|2|auto], v2 default auto; output filename
  uses resolved cols. fit1page.py/sbp_to_pdf.py accept --converter PATH
  and cols=auto (sbp --cols auto requires v2). convert.sh honours
  CHORDPRO_CONVERTER env var.
- Fix 3: folder mode removed in v2 (single file only, clear error).
- Fix 4: all colours in theme.json next to v2 (v1 colours shipped;
  missing/invalid -> built-in defaults). Verified with a test theme
  (blue chords, pink chorus) and missing-theme fallback.
Verified 2026-11-25: P-Mall + MNW sets with v2 (cols 2): bodies identical
to v1 outputs, headers corrected (127, 72 sbp, 93 no wrap, We Are World
no BPM label, MNW 149/87/60/135/130/143/116/132). Auto: P-Mall all stay
2-col; MNW 5 songs -> 1-col (愛是這樣甜, 愛在陽光空氣中, 愛是永恆, 紗籠女郎,
失戀), 3 stay 2-col. Auto combined PDFs in output/*_set_auto_1page.pdf.
- v2 IS NOW DEFAULT (Edwin approved 2026-11-25): fit1page.py, sbp_to_pdf.py
  and convert.sh all default to chordpro2pdf_v2.py with auto columns.
  v1 fallback: --converter chordpro2pdf.py (fit/sbp, with --cols 1|2) or
  CHORDPRO_CONVERTER=chordpro2pdf.py (convert.sh). Chat flow unchanged:
  explicit "1 col"/"2 col"/"Same" (=2 col fit) instructions override auto.
- CHRISTMAS THEME APPLIED (Edwin approved 2026-11-25): theme.json now holds
  the Christmas palette (gold chorus, pine verse, silver intro/transition,
  holly-red default + chords, deep-green section headers, cranberry remarks,
  gold header rule). Previous v1 colours saved as theme_default.json;
  Christmas palette also kept as theme_christmas.json. Swap back by copying
  theme_default.json over theme.json.
- v3 SPEC AGREED (2026-11-26, mockups only — NOT yet built): balanced
  columns (split at section boundary nearest half height), section headers
  coloured to match box border, chords 11pt, section headers 14pt,
  fill-the-page scaling in fit wrapper (try larger factors first),
  rounded corners (6pt) + 1pt full border (thick left accent kept),
  title spacing (5pt under title row), Bridge gets own theme colour:
  winter ice blue (bg #e1f5fe, border #0277bd) — Edwin picked it over
  Advent purple / midnight blue / candy raspberry. Mockup PDFs:
  output/variantA_current.pdf, variantB_balanced_matched.pdf,
  variantC_big_balanced.pdf, variantD_rounded.pdf,
  variantE_bridge_titlespace.pdf, variant_bridge_ice.pdf (final look).
  Build as chordpro2pdf_v3.py when Edwin says go ahead.
- v3 spec addition (2026-11-26): trailing "(Last updated: ...)" remark
  (+ optional "(by ...)" line) at end of song is detected by wording
  (trailing lines only, must start "Last updated:", NO ISO-date check —
  Edwin's call), removed from body, shown italic grey top-right in the
  header, aligned with the title row (Variant G look). Lone "(by ...)"
  without Last updated stays put. Mockups: variantF2 (above Key line,
  superseded), variantG_updated_topaligned.pdf (final look).
- v3 BUILT (2026-11-26, Edwin: "yes, go ahead"): chordpro2pdf_v3.py
  (MD5 a716a3a21760d0f30a723e3b20fc81c2) with all 9 agreed changes
  (balanced columns, matched header colours, chords 11pt / headers 14pt,
  rounded 6pt + 1pt border, title spacing 5pt, Bridge winter ice blue,
  Last-updated -> header top-right italic grey, '>' -> play triangle
  with italic kept). fit1page.py now tries factors 1.15 -> 0.70
  (fill-the-page) and rejects factors where v3 reports OVERFLOW
  (line wider than column; overflow measured on final build only).
  Bridge added to theme.json + theme_christmas.json (v2 ignores it).
  Fixes found in testing: remark text XML-escaped before triangle
  substitution ("(<Verse 2 music only>)" etc. now print literally —
  v2 silently ate such remarks); sbp_to_pdf deletes stale per-song
  PDFs before each fit run; header colWidths back to [avail-200, 200]
  (220 clipped long subtitles). Verified: both sets 4/9 pages, bodies
  match v2 text (plus the two previously-eaten remarks), no blocks.
  Sample outputs: output/2026-12-12_P-Mall_set_v3_auto_1page.pdf,
  output/2026-12-17_MNW_Dinner_set_v3_auto_1page.pdf.
  NOT yet default — awaiting Edwin's approval to flip defaults.
- v3 is DEFAULT (2026-11-26, Edwin approved): fit1page.py, sbp_to_pdf.py
  and convert.sh (CHORDPRO_CONVERTER) now default to chordpro2pdf_v3.py.
  Fallbacks: --converter chordpro2pdf_v2.py (v2) / chordpro2pdf.py (v1).
  Verified with a default fit run (triangle + header updated line present).

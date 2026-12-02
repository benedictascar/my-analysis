# Quote mismatches: run pilot_v1

Made by `src/07_quote_check.py` on 2026-12-01T12:01:02+00:00.
Config `configs/aes2_pilot.yaml` (sha256 9871a2a5c75e...). Evidence files: 12; quotes checked: 370.

- **Strict** (whitespace collapsed only): not found 2 of 370.
- **Normalised** (also control characters removed, curly quotes/dashes mapped to plain ones): not found 0 of 370.

Every strict mismatch is listed below; 'Found after normalisation' says whether it matches under the normalised rule. Strict rule: a quote counts as verbatim if it appears in the essay after collapsing whitespace. Similarity is difflib's SequenceMatcher ratio (0-1) against the most similar run of essay words. Guess rules: ellipsis joining verbatim parts -> elision; same text ignoring case and punctuation -> punctuation/capitalisation; similarity >= 0.9 -> small edit; >= 0.6 -> paraphrase or heavier edit; below -> no similar passage found.

## 1. Essay c6ec467, criterion evidence_sources

- **Found after normalisation:** yes
- **Similarity:** 0.988
- **Guess:** encoding: found after removing control characters and mapping curly quotes/dashes to plain ones

Quote:

> It reminds me most of Middle Butte in the Snake River Plain of Idaho, says Garvin.

Most similar passage in the essay:

> It reminds me most of Middle Butte in the Snake River Plain of Idaho, says Garvin.

## 2. Essay c6ec467, criterion mechanics

- **Found after normalisation:** yes
- **Similarity:** 0.986
- **Guess:** encoding: found after removing control characters and mapping curly quotes/dashes to plain ones

Quote:

> on April 8, 2001a cloudless summer day in CydoniaMars Global Surveyor

Most similar passage in the essay:

> on April 8, 2001a cloudless summer day in CydoniaMars Global Surveyor


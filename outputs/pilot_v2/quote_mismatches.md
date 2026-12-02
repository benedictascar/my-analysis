# Quote mismatches: run pilot_v2

Made by `src/07_quote_check.py` on 2026-12-01T14:49:09+00:00.
Config `configs/aes2_pilot_v2.yaml` (sha256 d7d5711a1bf9...). Evidence files: 12; quotes checked: 363.

- **Strict** (whitespace collapsed only): not found 7 of 363.
- **Normalised** (also control characters removed, curly quotes/dashes mapped to plain ones): not found 6 of 363.

Every strict mismatch is listed below; 'Found after normalisation' says whether it matches under the normalised rule. Strict rule: a quote counts as verbatim if it appears in the essay after collapsing whitespace. Similarity is difflib's SequenceMatcher ratio (0-1) against the most similar run of essay words. Guess rules: ellipsis joining verbatim parts -> elision; same text ignoring case and punctuation -> punctuation/capitalisation; similarity >= 0.9 -> small edit; >= 0.6 -> paraphrase or heavier edit; below -> no similar passage found.

## 1. Essay 3496a0a, criterion mechanics (count example)

- **Found after normalisation:** no
- **Similarity:** 0.958
- **Guess:** small edit: e.g. a corrected typo or a changed word

Quote:

> the face is a very false idea coming from the people minds, Now that the facts has been out

Most similar passage in the essay:

> the face on Mars is a very false idea coming from the people minds, Now that the facts has been out

## 2. Essay 3a2b8f0, criterion mechanics (count example)

- **Found after normalisation:** no
- **Similarity:** 0.927
- **Guess:** small edit: punctuation or capitalisation only

Quote:

> bush wonthe election

Most similar passage in the essay:

> Bush wonthe election,

## 3. Essay 7144371, criterion organisation / conclusion

- **Found after normalisation:** no
- **Similarity:** 0.984
- **Guess:** small edit: punctuation or capitalisation only

Quote:

> the fuel is hurting the enviroment and everyone should help out.

Most similar passage in the essay:

> The fuel is hurting the enviroment and everyone should help out.

## 4. Essay b567018, criterion position

- **Found after normalisation:** no
- **Similarity:** 0.995
- **Guess:** small edit: e.g. a corrected typo or a changed word

Quote:

> I think voting should be by popular vote because it lets the citizens choose who they want there leader to be.

Most similar passage in the essay:

> I thi9nk voting should be by popular vote because it lets the citizens choose who they want there leader to be.

## 5. Essay c6ec467, criterion evidence_sources

- **Found after normalisation:** yes
- **Similarity:** 0.988
- **Guess:** encoding: found after removing control characters and mapping curly quotes/dashes to plain ones

Quote:

> It reminds me most of Middle Butte in the Snake River Plain of Idaho, says Garvin.

Most similar passage in the essay:

> It reminds me most of Middle Butte in the Snake River Plain of Idaho, says Garvin.

## 6. Essay c6ec467, criterion mechanics

- **Found after normalisation:** no
- **Similarity:** 0.977
- **Guess:** small edit: e.g. a corrected typo or a changed word

Quote:

> On April 8, 2001a cloudless summer day in CydoniaMars Global Surveyor drew close enough

Most similar passage in the essay:

> on April 8, 2001a cloudless summer day in CydoniaMars Global Surveyor drew close enough

## 7. Essay d4df1ab, criterion language / vocabulary

- **Found after normalisation:** no
- **Similarity:** 0.971
- **Guess:** small edit: punctuation or capitalisation only

Quote:

> This classifies six basic emotions.

Most similar passage in the essay:

> this classifies six basic emotions.


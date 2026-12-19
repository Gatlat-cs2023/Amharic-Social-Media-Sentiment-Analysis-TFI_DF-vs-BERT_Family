# Labeling guide (Amharic YouTube comments)

**Unit:** one top-level comment. **Target:** the overall sentiment *the commenter expresses* (attitude, emotion, evaluation), not whether the event they discuss is good or bad.

**Labels (`label`):** `positive`, `negative`, `neutral`.
**Skip (`skip_reason`, leave `label` empty):** `not_amharic`, `spam`, `unclear`, `mixed`, `other`.
Skipping biases the data toward easy comments, so skip rates are reported by reason. Do not skip just because a comment is hard; use `unclear` only after ~20 seconds.

## Decision order (stop at the first rule that applies)
1. **Language.** Amharic in Ethiopic script **or Latin-script Amharic (transliterated)** is kept. English or another language -> skip `not_amharic`. Mixed Amharic + English: keep if the Amharic carries the meaning.
2. **Spam / promotion.** Ads, "subscribe to my channel", link-only, copy-paste promotion -> skip `spam`.
3. **Understandable?** Cannot tell what is meant, or sarcasm not clear from the text itself -> skip `unclear`.
4. **Positive:** praise, thanks, joy, admiration, congratulations, blessings for a person, hope, approval.
5. **Negative:** criticism, insult, anger, mockery, disgust, **sadness, grief, sympathy for suffering, worry/concern, fear**, calls for punishment. (Concern comments are negative.)
6. **Neutral:** questions, requests for information, factual statements, repeating the news, greetings or tags without feeling ("first", "hello from Gambella"), off-topic remarks with no attitude.
7. **Mixed:** both positive and negative present -> label the main point (usually the last clause). If truly balanced -> skip `mixed`.
8. **Sarcasm:** if the intended meaning is clear from the text, label the intended sentiment; otherwise skip `unclear`.
9. **Prayers:** blessing/thanks to someone -> positive. Plea for help in a bad situation, or grief -> negative. "May God help us" with no clear feeling -> `unclear`.
10. **Emoji** count as evidence together with the words.

Illustrative examples (replace with your own pilot examples as the rules settle):

| Comment | Label |
|---|---|
| በጣም ጥሩ ስራ ነው እናመሰግናለን (very good work, thank you) | positive |
| betam tiru sira new (Latin script: very good work) | positive |
| አሳፋሪ ነው (it is shameful) | negative |
| በጣም ያሳዝናል (very sad) | negative |
| ይህ ቪዲዮ መቼ ነው የተቀረጸው? (when was this recorded?) | neutral |

## Notes column
- `toxic`: insults, hate or threats (needed for the audit). Label its sentiment as usual; **never copy the content into notes**.
- Anything to discuss in the report (`sarcasm`, `code-switch`, `negation`).

## Privacy (done after labeling, in one pass)
- A helper column `name_flag` marks rows likely to contain a name, an address or an ID number. Only flagged rows are reviewed.
- Names of **private people** (commenters, victims, relatives, neighbours) -> `<NAME>` in `text`, with `y` in `name_replaced`. Public figures (politicians, officials, artists) stay.
- Exact private addresses or ID numbers -> `<LOCATION>` or `<ID>`. City and region names stay.
- URLs, emails, @handles and phone numbers are already replaced by script.
- Limit: unflagged names may remain; reported in the paper.

## Protocol
1. **Pilot:** label the first 50 rows, refine the rules, log every change below, then **relabel the pilot with the final rules**. Freeze the guide after that; later changes must be logged and earlier items re-checked.
2. **Order:** follow row order (c00001, c00002, ...). The sheet is shuffled, so any prefix is a random sample.
3. **Pace:** batches of ~50 with breaks. Note the date of each batch (needed for the retest gap).
4. **Test-retest:** blind relabel of 150 random labeled comments at least 24 h later; report Cohen's kappa as intra-annotator agreement.
5. **Anchor:** label 100 AfriSenti Amharic dev tweets blind with this guide and compare with their gold labels.
6. **Limitation to state:** one annotator labeled all data.

## Rule change log
| Date | Rule | Change | Items rechecked |
|---|---|---|---|
| | | | |
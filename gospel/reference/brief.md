# Writing gospel scripts like the target

No gospel target video yet: write to the lore target's craft (below) until one is put in `gospel/reference/`.

## What the target does (lore/reference, measured 2026-12-11)
- 23.9 min, ~4,700 words (~196 a minute), 517 sentences: median 8 words a sentence, 90% at 17 or fewer. Five questions in all.
- **Cold open on the climax image, then one question.** It starts on the end state (the god on his throne, still masked),
  asks the one question the whole video answers (why keep the mask?), then: "to answer that, we have to go back".
- **Chronological after the open,** in short episodes. Each episode ends on a turn or a dry irony in one short sentence
  ("Naturally, he found a way to spoil it."). Nobody is introduced without a one-line character note.
- **One concrete fact a sentence,** said plainly, picturable (every sentence becomes a shot at ~2 s a cut). No abstract
  summary sentences; feelings are shown by what people do.
- **Returns to the opening image at ~80%** ("This is the throne at the center of the world"), now understood.
- **Ends with a run of parallel short sentences** that recap the ironies, then answers the opening question in one line.

## Our format
- `<genre>/videos/<id>/script.json`, validated by `schemas/script_schema.py`: character bible, then chapters -> scenes
  -> lines. Every line is one sentence: `say`, `by` (speaker), `actors`, each actor's `emotion` + `intensity` and `action`.
  Nothing is guessed from the words: a line that names a prop or an acted verb needs it in its labels.
- Length: our voice reads ~170 words a minute, so 15-20 min = **2,600-3,400 words**, ~200 lines in 7-9 chapters.
- Keep the target's sentence shape: one fact a line, 6-12 words typical, a short punch line ending each episode.

## gospel specifics
- A gospel story or parable retold in our own words; each line keeps its `verse` reference.
- Cold open on the story's turning point (the father running, the stranger kneeling at the roadside), then the question
  the teaching answers. The characters speak their key lines in their own voices.
- End by making the teaching plain in one or two sentences, after the recap run.
- Model: `gospel/videos/the-good-samaritan/script.json`.

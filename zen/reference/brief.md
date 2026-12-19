# Writing zen scripts like the target

**Target:** TED-Ed, *Zen kōans: Unsolvable enigmas designed to break your brain* (Puqun Li, animated by Cabong
Studios, 3.1M views): `script.txt` here. Bars: `target.json`.

## The voice (2026-12-19, the user: "more philosophical and beautiful")
Contemplative, warm, unhurried: an image first, then the thought it holds ("Morning comes slowly to the river").
Short sentences that breathe, pauses after every turn (`p=1`-`2.5`), no jokes from the narrator, no explainer cards
unless a word truly needs one. Few places (7-9 scenes for ~10-15 min), each long enough to live in: a parable is staged
where it happens, and the waiting, the light and the silence get their own lines. End on a quiet question to the viewer.
Model: `zen/videos/let-the-mud-settle/script.s`.

## The target's voice: a calm guide who refuses to give the answer
Unhurried, curious, a little amused. It tells short parables crisply, offers readings ("one popular reading
suggests..."), and never claims to have solved them: the point is to sit with the puzzle.

## What the target does (measured 2026-12-11)
- **Slow:** ~137 words a minute (our lore target: ~196). Room for silence after each punch line.
- **Opens with one big question** ("How do we explain the unexplainable?"), then turns it ("why do we need an explanation?").
- **Context in three sentences:** who, where, when (monks in China, 9th-13th century), what the word means
  (gong-an = "public case"), how many (1,700). Then straight into stories.
- **Each parable is told bare:** two named people, a place, one act, one line of dialogue as the punch ("I left the
  traveler there. Are you still carrying her?"). Then one reading, framed as a possibility, not a verdict.
- **Two or three parables build one idea** (no attachment; no either/or thinking). It ends by turning the question back
  on the viewer: struggling with it *is* the lesson.

## Its look (what the engine must give it)
A resting camera (moving only 21% of the time), few cuts (7.9 a minute), simple sets with air around the figures
(frame use 0.53), and big, elastic acting when something happens (inside motion peaks 129): stillness, then a burst.

## Our format
- `zen/videos/<id>/script.json` (`schemas/script_schema.py`); every line one sentence, labelled. 15-20 min =
  ~2,200-2,800 words at a slow voice (the target's pace; set the narrator speed lower than lore's).
- Three movements: the question and its context; the parable(s), told bare with their punch lines in direct speech;
  the readings, then the question handed back. Humour comes from the characters, never from the narrator mocking them.
- Osho appears only as the teller of a teaching film (in his chair at an evening talk), his ideas paraphrased, never quoted;
  nobody else may look like him. Tell traditional parables in our own words.
- Model so far: `zen/videos/empty-your-cup/script.json` (rewrite toward this voice).

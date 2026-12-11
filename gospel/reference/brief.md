# Writing gospel scripts like the target

**Target:** BibleProject, *The Birth of Jesus: Luke 1-2* (2.9M views): `script.txt` here (and `script_parables.txt`,
their *Why Jesus Told Parables*, for how they explain a parable). Bars: `target.json`.

## The voice: a teacher reading the text with you
Not a storyteller doing voices and not a hype explainer: a Bible teacher walking a friend through the passage and
showing how it is *built*. The story is told in order, and every few sentences the teacher steps back to say why it
matters: "And Luke's setting up a parallel here, with Abraham and Sarah..."

## What the target does (measured 2026-12-11)
- ~180 words a minute, conversational: contractions, "freaks him out", "their minds are blown". Questions it answers at
  once ("What's this all about? Well...", "But how is he going to arrive?").
- **Opens on the place and its promise,** not on the climax: Jerusalem, the temple, what the prophets said God would do there.
- **Each scene: what happens -> what it echoes -> what it means.** It links each moment back to the Hebrew Scriptures
  (a barren couple = Abraham and Sarah; the Spirit over Mary = the Spirit over the waters in Genesis 1). It gives what
  names mean (Jesus = "the Lord saves"), and the political setting in one line (Herod, a puppet king under Rome).
- **One big idea runs through it** (God's kingdom turns the world upside down) and every scene adds a piece of it. The
  narrator says it outright at the end: "everything is backwards in Luke's story, and that's the point."
- People's key words in direct speech (Mary: "how is this possible?"); the narration reacts like a person ("Exactly!").

## Its look (what the engine must give it)
Long shots (median 7.9 s) in open, painted space (frame use 0.44): a few figures, a lot of sky and land, light doing
the mood. Energy comes from figures acting (a shepherd recoiling, Mary looking up), not from cutting. Maps when the
story moves between places.

## Our format
- `gospel/videos/<id>/script.json` (`schemas/script_schema.py`); every line one sentence, labelled speaker, actors,
  emotion, action and `verse`. 15-20 min = 2,600-3,400 words at our ~170 words a minute.
- Chapters follow the passage's own sections. In each, alternate story lines and "why it matters" lines; "why it
  matters" lines still stage someone (the teacher points at the scroll, a map pin, the Old Testament scene as a cutaway).
- End with the one big idea in two plain sentences, then a single line inviting the viewer to read the passage.
- Model so far: `gospel/videos/the-good-samaritan/script.json` (rewrite toward this voice).

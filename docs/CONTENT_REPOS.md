# The content repos and the 2D engine

Four repos work as one studio (`~/Music/live/studio/`):

| Repo | Writes | The 2D engine animates | Look (theme) |
|---|---|---|---|
| `life-of-jesus-video` | `longform/videos/*.json`, `shorts/stories*.json` | every long video and Short | `gospel`: serif titles, gold, warm dips |
| `osho-video` | same layout | every long video and Short | `zen`: serif, saffron, rice-paper dips |
| `lore-engine` | `content/lore_content.xlsx` | only `Videos.method = legend` (Flow-drawn); its Shorts tab | `lore`: comic-yellow lettering, red accent, fade to black |

`lore-engine`'s famous and public_domain videos stay in its own comic pipeline (`./lore.sh render`); nothing here
touches them. One command makes the next long video and Short for every channel:

```bash
~/Music/live/studio/generate              # 3 long videos + 3 Shorts, rendered on GitHub
~/Music/live/studio/generate --status     # what is made / next
```

Custom long videos can also be scripted in this repo: `videos/<id>/source.json` in the same beat shape, with `"custom": true`, `"channel"` (which channel's look and queue) and `"order"`. generate makes these before that channel's library (rendered with `source=local`).

## The contract (what the engine reads)

**Jesus / Osho.** A beat: `say`, `land` (or `ground`), `sky`, `fx`, `cast` [{`k`, `x`, `y`, `s`, `flip`, `acts`}]. Every
`k` must be a drawn asset (people, props, `crowd`); an unknown one stops the render with
`art missing for: …`. Acts the engine performs: walk, run, climb (`to` = height), fly, drift, glide, roll, raise,
reach, bless, lower, stand, kneel, bow, sit, lie, collapse, rock, dance, whirl, sink, grow, appear, vanish, breathe,
flicker. Narration verbs (knelt, wept, said, pointed…) add gestures by themselves; quoted speech lip-syncs on the
speaker in that character's own voice, so name the speaker in the sentence ("Jesus said: …", "… asked Peter.")
or the line before. Speech the engine hears: quote marks, a colon after a speech verb (said, asked, taught,
saying…), King James *thou/thee/ye* lines, and "I …, he says." A colon after anything else stays narration.

**Lore.** A legend video = a `Videos` row with `method = legend` + its `Scenes` rows + one `Shorts` row. Per scene the
engine reads `narration` (spoken, word for word), `visual` (staging: place, light, who and what is in the shot),
`characters` (char ids), `fx`, `chapter` and `template = title` (chapter breaks). Rows without narration (sting,
end screen) are skipped. Characters the engine has drawn: `GOLEM`, `RABBI`, `SHJACK`, `HEROJACK`, `JANE`; a new legend
character needs a cutout design in `assets/build_cutout.py` (`PEOPLE` + `lore_source.ART`) first.
Each legend is drawn in its period (from its characters: Victorian London for Spring-heeled Jack, Prague c. 1580 for
the golem). People a `visual` describes are cast in that dress: gentlemen/aristocrats, ladies, servants, workmen,
boys, constables, soldiers/sentries, the Lord Mayor, the Duke of Wellington (London); townsmen, townswomen, Emperor
Rudolf II (Prague); crowds in period dress. If the narration names a role ("the Duke of Wellington") a generic
figure in the shot is drawn as that person. Indoor visuals (hall, club, office, study, room) use a panelled room,
an attic visual the timbered attic. Each sentence of a row is its own shot.

## Prompts to paste into a Claude session in each content repo

### life-of-jesus-video and osho-video

> Our videos are also made as 2D cutout animation by the engine repo `Aayush-13-cpu/2D-Animations`
> (`engine/fetch_source.py` reads `longform/videos/*.json` and `shorts/stories*.json` exactly as they are).
> When you write or edit a story: keep the beat shape (`say`, `land`, `sky`, `fx`, `cast` with `k/x/y/s/flip/acts`);
> use only cast kinds and acts listed in that repo's `docs/CONTENT_REPOS.md`, or say clearly which new kind is needed
> so the art can be drawn first; `climb` takes `to` as a height (y); name who speaks in the sentence that introduces a
> quote ("The angel said: …"), because the speaker's mouth and the camera follow that name; describe real motion
> with acts (walk/run with a `to`) rather than placing a figure twice. Do not rename or move these files.

### lore-engine

> Legend videos (`Videos.method = legend`) are also made as 2D cutout animation by `Aayush-13-cpu/2D-Animations`
> (`engine/lore_source.py` reads `content/lore_content.xlsx`). Comic videos are unaffected. For every legend scene:
> write the `visual` so it names the place (street, lane, river bank, common, forest, room), the light (night,
> moonlit, dusk, dawn, lantern, candle, storm) and who is in the shot; put every named character in `characters`
> (char ids from the Characters tab); use `fx` only from rain, dust, fog, smoke, embers, stars; start each chapter
> with a `template = title` row; keep one `Shorts` row per legend video with `from_scene`/`to_scene`. A new legend
> character must be added to the Characters tab (`drawn_by = flow`) and reported, so the 2D engine can draw it before
> that video is generated. Keep the sheet's column names unchanged.

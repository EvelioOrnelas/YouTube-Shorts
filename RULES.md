# Channel rules

These are the owner's standing rules for every video. Check them before writing or building anything.

## Story
1. **Every story is told in 2 parts** (2 Shorts). Part 1 builds to a cliffhanger. Part 2 pays it off and ends on a final eerie twist.
2. **Every part ends on a cliffhanger line, then a hard cut to black.** Don't add a "To be continued" or "Part 2 tomorrow" end card, and don't explain the cliffhanger.
3. **Every part after Part 1 opens with a 1–2 line recap** (shown as a faded "PREVIOUSLY" flashback).
4. **Recurring characters.** Each story has a named cast in `story.json`. Every character has one voice, one look, one caption color, and one reference image, and these never change between parts.
5. **Follow the outline.** If a part changes the plan, update the outline in `story.json` in the same commit.
6. **Don't show a character before the story reveals them.**
7. **Original stories only.** No retold creepypastas, movies, books or urban legends, and no real people.
8. **PG-13:** no gore, sexual content or self-harm.
9. **Under 59 seconds; aim for 35–48 s per part.** That's usually 8–11 lines and 80–115 words, including the recap. Story Shorts lose viewers past about 50 s.

## Research (do this before writing each story)
R1. **Trend scan.** Read the newest file in `research/trend-scan-*.md`. If it's more than 7 days old, run a new scan first: search the web for what's trending in scary and horror Shorts and TikTok (setups, hook styles, lengths). Save it as `research/trend-scan-YYYY-MM-DD.md`. Borrow *patterns*, never plots (rule 7 still applies).
R2. **Story log.** Read `research/story-log.md`. Don't reuse a setup type or threat from either of the last 2 stories. After writing, add the new story's row.
R3. **Our own numbers.** Once videos have been public for 48 hours or more, note their viewed-vs-swiped rate and average % viewed in the story log's Results column (the owner can read them from YouTube Studio if Claude can't reach Analytics). Lean toward the hook styles that win.
R4. **Write down the reasoning.** In `story.json`, add a `research` field: which trend or pattern this story draws on, and why its hook should stop the scroll.

## Hook and pacing
H1. **The first line is the strangest moment, not setup.** Line 1 must contain a specific, wrong-feeling fact (e.g. "My doorbell cam showed me coming home, ten minutes before I did."). Explain the backstory afterward, in one line at most.
H2. **The first frame matches the first line,** and something visibly odd is already on screen. Never open on an establishing shot.
H3. **Something new on screen every 3–4 seconds** (a new still, a camera move to a new detail, or a clip). No line holds one image longer than about 4 s.
H4. **Part 1 ends on a choice or a reveal the viewer will argue about** in the comments, not just a noise.
H5. **Vary the formula.** "One rule," late-night phone calls or knocking, and voice copying are rested until the story log shows 3 stories without them.

## Look and sound
10. **3D style (route B).** Pixar-style 3D AI stills of the cast and sets, generated with Higgsfield using each character's reference image. They're animated in `engine/build.py` with camera moves, depth and flicker, plus **2–3 real AI video clips** at the key beats (the reveal and the cliffhanger).
11. **Budget:** about 20–25 Higgsfield credits per video. Quote the exact cost and get the owner's OK before generating.
12. **Narration** is a female voice (the lead's voice when she narrates in first person). Character lines use the character's own voice, with a colored italic caption and a name tag.

## Publishing
13. **Upload as private as soon as a video finishes rendering.** This is a standing approval from the owner, so don't ask first. The owner reviews each video and publishes it himself. Never upload as public or unlisted.
14. **Don't notify subscribers** on upload.
15. After each upload, record the YouTube ID in `story.json` and rerun `engine/catalog.py`.

## YouTube metadata
Every `script.json` carries `youtube_title`, `description`, `tags`, `pinned_comment` and `playlist`.

16. **Title:** hook first, 40–50 characters, no hashtags. Name the rule or the threat (e.g. "My Motel Had One Rule: Never Open Room 6"). Multi-part stories end with `(Pt N)`.
17. **Description:** 1–2 first-person lines that tease the hook without spoiling the cliffhanger, then a call to follow, then exactly three hashtags on the last line: `#scarystories #horrorstories #shorts`.
    - Part 1 says "Part 2 is next. Follow so you don't miss it." Never promise a day ("tomorrow"), since the owner picks the publish time.
    - Part 2 says "Watch Part 1 first:" with Part 1's link.
    - One-part stories say "A new original scary story every night. Subscribe so you don't miss one."
18. **Tags:** 8–10, specific to the story (setting, threat, story name) plus `scary stories`, `horror stories`. Don't tag `shorts`.
19. **Pinned comment:** one question about the mystery that invites a guess, ending with 👀. The owner pins it after publishing.
20. **Playlist:** every multi-part story gets a playlist named after the story, with parts in order. Once Part 2 is up, set Part 1's "Related video" to Part 2.
21. **Upload settings:** Not made for kids · Category: Entertainment (`category_id` 24) · AI disclosure ("altered or synthetic"): **No** for the stylized 3D look, since YouTube doesn't require it for animated content. Answer **Yes** if a video ever uses photorealistic people or places.

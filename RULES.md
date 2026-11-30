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
9. **Under 59 seconds.** That's usually 9–12 lines and 90–130 words, including the recap.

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

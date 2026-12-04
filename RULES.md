# Channel rules

These are the owner's standing rules for every video. Check them before writing or building anything.

## Schedule (owner, 2026-12-03)
S1. **3 stories a week, not 7.** Part 1s go public **Monday, Wednesday and Friday**; each Part 2 goes public the **next evening** (Tue, Thu, Sat). Something new is posted 6 days a week.
S2. **Publish time: 5–6 PM Mountain** (7–8 PM ET). Friday gets the week's strongest story (best Shorts day in the 2026 studies).
S3. A story must be written, built and uploaded (private) **by the day before** its Part 1 publish day. The story chat writes a story only when the next publish slot needs one.

## Story
1. **Every story is told in 2 parts** (2 Shorts). Part 1 builds to a cliffhanger. Part 2 pays it off and ends on a final eerie twist.
2. **Every part ends on a cliffhanger line, then a hard cut to black.** Don't add a "To be continued" or "Part 2 tomorrow" end card, and don't explain the cliffhanger.
3. **Every part after Part 1 opens with a 1-line recap** (shown as a faded "PREVIOUSLY" flashback). **Part 2 must still make sense to someone who never saw Part 1**: open on its own strange moment, recap in one line, done. (Part 2s get only ~5% of Part 1's views; most Part 2 viewers arrive cold from the feed.)
4. **Recurring characters.** Each story has a named cast in `story.json`. Every character has one voice, one look, one caption color, and one reference image, and these never change between parts.
5. **Follow the outline.** If a part changes the plan, update the outline in `story.json` in the same commit.
6. **Don't show a character before the story reveals them.**
7. **Original stories only.** No retold creepypastas, movies, books or urban legends, and no real people.
8. **PG-13:** no gore, sexual content or self-harm.
9. **30–38 seconds per part (hard max 40 s).** That's usually 6–8 lines and 60–85 words, including the recap. Cut setup and middle, never the hook or the cliffhanger. (Our data, Dec 2026: Doorbell Cam at 42 s held viewers best; Snow Cabin at 51 s lost most viewers between 3 s and 25 s.)
10. **Shared town.** Stories are set in the same fictional town. Plant one small recurring detail per story (the same sign, radio station, side character or street name) so viewers can connect them. It never replaces the story's own hook.
11. **Ordinary-tech format first.** Lean toward everyday devices and footage catching something impossible: doorbell/security cams, baby monitors, voicemails, dash cams, smart speakers, phone photos. This is our best-performing format (Doorbell Cam). Still follow R2 (no repeat of the last 2 stories' setup).

## Research (do this before writing each story)
R1. **Trend scan.** Read the newest file in `research/trend-scan-*.md`. If it's more than 7 days old, run a new scan first: search the web for what's trending in scary and horror Shorts and TikTok (setups, hook styles, lengths). Save it as `research/trend-scan-YYYY-MM-DD.md`. Borrow *patterns*, never plots (rule 7 still applies).
R2. **Story log.** Read `research/story-log.md`. Don't reuse a setup type or threat from either of the last 2 stories. After writing, add the new story's row.
R3. **Our own numbers.** Once videos have been public for 48 hours or more, note their viewed-vs-swiped rate and average % viewed in the story log's Results column. Claude can pull them through Zapier's YouTube "Make API GET Request" to `https://youtubeanalytics.googleapis.com/v2/reports` (ids=channel==MINE; metrics views,averageViewDuration,averageViewPercentage; dimensions video; for a retention curve use metrics audienceWatchRatio,relativeRetentionPerformance with dimensions elapsedVideoTimeRatio and filters video==ID). Data lags 1–2 days; the built-in browser on YouTube Studio is the fallback. Lean toward the hook styles that win.
R4. **Write down the reasoning.** In `story.json`, add a `research` field: which trend or pattern this story draws on, and why its hook should stop the scroll.

## Hook and pacing
H1. **The first line is the strangest moment, not setup.** Line 1 must contain a specific, wrong-feeling fact (e.g. "My doorbell cam showed me coming home, ten minutes before I did."). Explain the backstory afterward, in one line at most.
H2. **The first frame matches the first line,** and something visibly odd is already on screen. Never open on an establishing shot.
H3. **Something new on screen every 2–3 seconds** (a new clip, a cut to a new detail, or a camera move). No shot holds longer than about 3 s.
H4. **Part 1 ends on a choice or a reveal the viewer will argue about** in the comments, not just a noise.
H5. **Vary the formula.** "One rule," late-night phone calls or knocking, and voice copying are rested until the story log shows 3 stories without them.
H6. **Stakes by ~8 seconds.** By the end of line 2 or 3 the viewer must know the threat or the rule and why it matters. Our retention leak is seconds 3–25; no slow build-up.

## Look and sound
12. **Full animation (owner's choice, 2026-12-03).** Every line gets its own AI video clip in the Pixar-style 3D look; no static stills in the final video. Method as in the playbook: each line's still (made from the character's reference image) is the clip's `start_image`, set `"clip": "clips/NN.mp4"` on every line, build with `engine/build.py`. Talking-character shots for key lines.
13. **Model and budget.** Full animation on `seedance_2_5` 480p costs 3 credits/s (about 100–115 per 35 s part, ~1,300 credits/month at 3 stories a week, more than the Plus plan's 1,000). **First test `seedance_2_0` Mini (0.5 credits/s, about 18 per part)** on one part; if the owner approves the quality, Mini becomes the default and 2.5 is used only for talking shots and the cliffhanger. **Standing approval (owner, 2026-12-03):** once a paid Higgsfield plan is active, generate without asking, keeping the month under 900 credits (target ≤ 60 per story); never buy plans or credits.
14. **Narration** is a female voice (the lead's voice when she narrates in first person). Character lines use the character's own voice, with a colored italic caption and a name tag.

## Publishing
15. **Upload as private as soon as a video finishes rendering** (standing approval, don't ask). Never upload as public or unlisted.
    **Automated publishing (owner, 2026-12-03):** the "NightlyCine publish" scheduled task makes each part public on its schedule slot (S1–S2) without asking the owner: status public, playlist public, Part 1 → Part 2 description link, engagement comment, Related video when the browser is reachable. Production is done by the "NightlyCine story + build" scheduled task (Sun/Tue/Thu).
16. **Don't notify subscribers** on upload.
17. After each upload, record the YouTube ID in `story.json` and rerun `engine/catalog.py`.

## YouTube metadata
Every `script.json` carries `youtube_title`, `description`, `tags`, `pinned_comment` and `playlist`.

18. **Title:** hook first, 40–50 characters, no hashtags. Name the rule or the threat (e.g. "My Doorbell Cam Saw Me Get Home First"). Multi-part stories end with `(Pt N)`.
19. **Description:** 1–2 first-person lines that tease the hook without spoiling the cliffhanger, then a call to follow, then exactly three hashtags on the last line: `#scarystories #horrorstories #shorts`.
    - Part 1 says "Part 2 is next. Follow so you don't miss it." Never promise a day ("tomorrow"), since the owner picks the publish time.
    - Part 2 says "Watch Part 1 first:" with Part 1's link.
    - One-part stories say "A new original scary story every night. Subscribe so you don't miss one."
20. **Tags:** 8–10, specific to the story (setting, threat, story name) plus `scary stories`, `horror stories`. Don't tag `shorts`.
21. **Pinned comment:** one question about the mystery that invites a guess, ending with 👀. The owner pins it after publishing.
22. **Playlist:** every multi-part story gets a playlist named after the story, with parts in order. **Once Part 2 is public, set Part 1's "Related video" to Part 2** in YouTube Studio (the API can't; use the built-in browser — the channel's advanced-features verification was submitted 2026-12-03).
23. **Upload settings:** Not made for kids · Category: Entertainment (`category_id` 24) · AI disclosure ("altered or synthetic"): **No** for the stylized 3D look, since YouTube doesn't require it for animated content. Answer **Yes** if a video ever uses photorealistic people or places.

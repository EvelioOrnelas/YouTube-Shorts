# Build notes: 0006 The Forty-First Searcher

For the chat that builds the videos. The story is final: both scripts are written (`part-1/script.json`, `part-2/script.json`). Follow `RULES.md` and the project playbook, and don't change any story lines without the owner's OK.

## What's done / what's not
- Done: cast, outline, story logic, research note, both scripts, YouTube metadata (titles, descriptions, tags, pinned comments, playlist name), story-log row.
- Not done: character reference images, scene stills, AI clips, voices, the build, the upload, the playlist.

## Order of work
1. **Quote the Higgsfield cost for both parts and get the owner's OK** before generating anything (budget: about 20–25 credits per video).
2. Make the character reference images (below) and save them to `characters/`. Record each Higgsfield job id in `story.json` under `cast.<id>.reference_image.higgsfield_job`.
3. Pick the voices (below) and record them in `story.json` under `cast.<id>.tts`.
4. Generate the scene stills and clips for Part 1 using the reference images, record the job ids under `assets` in `part-1/script.json` (same shape as Snow Cabin Part 1), then build:
   `python3 engine/build.py stories/0006-forty-first-searcher/part-1/script.json`
5. Do the same for Part 2.
6. Commit the scripts and stills to `main`, then the finished videos to the `videos` branch at `0006-forty-first-searcher/part-1.mp4` and `part-2.mp4`.
7. Upload both parts as private through Zapier (category 24, not made for kids, AI disclosure No, don't notify subscribers). Create the playlist **"The Forty-First Searcher"** with Part 1 then Part 2.
8. **Replace `PART1_ID`** in Part 2's description with Part 1's YouTube ID (before uploading Part 2, or update it after).
9. Record both YouTube ids, the playlist id (`youtube_playlist_id`) and the video lengths in `story.json`, set the part statuses, and rerun `python3 engine/catalog.py`.

## Characters (Pixar-style 3D, one reference image each)
| id | Who | Look | Voice | Caption color |
|---|---|---|---|---|
| `tess` | Tess, narrator and lead, early 20s | Determined, tired young woman, dark ponytail, olive rain jacket, headlamp around her neck, orange whistle on a cord | Female narrator voice, low and tense, a little breathless | White |
| `cal` | Cal, the extra searcher | Friendly ordinary man in his 40s, gray fleece, knit cap, short beard, easy smile, flashlight | Warm, gentle, reassuring male voice (see below) | Soft green |
| `ortiz` | Ranger Ortiz, 50s | Park ranger, tan uniform and campaign hat, reflective vest, clipboard, gray streak in her hair | Clipped, tired, authoritative older female voice, clearly different from Tess | Orange |
| `wren` | Wren, Tess's missing sister, about 18 | Bright, outdoorsy girl, curly hair, blue hiking jacket. Photo only. The red scarf appears **only** in Part 2's selfie and on the hooded woman | No lines | Red (unused) |

**Voice tricks (important):**
- Cal must sound genuinely kind in Part 1. Line 5 (the red scarf) is the hidden clue: read it casually and warmly, with no emphasis on "red scarf". Line 8 is a near-whisper.
- Part 2 line 7 ("You shouldn't have done that, Tess."): Cal's same voice, pitched down a little and gone flat, with no warmth.
- The hooded woman has no lines.

**Don't show Cal** before Part 1 line 4, and **don't show the hooded woman** before Part 2 line 10 (rule 6). In line 1 the extra is only a flashlight beam in the fog. Never show the woman's face.

**Keep the scarf consistent:** the flyer photo (Part 1 line 3, Part 2 line 4) has **no scarf**. The same bright red knit scarf appears in Wren's selfie (Part 2 line 3) and on the hooded woman (Part 2 line 11). That match is the whole twist.

## Part 1 scenes (10 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | `01-headcount` | ✅ | Hook frame: a line of searchers with flashlights at a foggy trailhead at night, Ortiz counting with her pen. One extra beam at the far end of the line, owner unseen |
| 2 | `02-ortiz-clipboard` | | Ortiz holding up the sign-in clipboard, frowning |
| 3 | `03-flyer` | | MISSING flyer stapled to a pine: Wren's photo, blue jacket, **no scarf** |
| 4 | `04-cal` | | First look at Cal, smiling, flashlight under his arm, Tess beside him |
| 5 | `05-cal-reassures` | | Cal's hand on Tess's shoulder, kind face. **Hidden clue line, keep it subtle** |
| 6 | `06-fog-search` | | Two flashlight beams cutting through thick fog between pines |
| 7 | `07-flashlight-off` | | Close-up of Cal's thumb on the switch, his beam gone, sfx click |
| 8 | `08-cal-dark` | ✅ | Cal lit only by Tess's flashlight, leaning in to whisper |
| 9 | `09-distant-lights` | | Far below, small flashlights gathering at the trailhead |
| 10 | `10-choose` | ✅ | Cal holding his hand out toward the dark trees, Tess frozen. Hard cut to black |

## Part 2 scenes (11 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | reuse Part 1 `01-headcount` / `10-choose` | | "PREVIOUSLY" recap line (`recap: true`). Copy those stills into `part-2/scenes/` or point the line at them |
| 2 | `01-tess-remembers` | | Tess's face changing, Cal's hand still held out at the edge of frame |
| 3 | `02-selfie` | | Tess's phone screen: Wren's selfie at the Blackpine trailhead sign, wearing a bright red knit scarf |
| 4 | `03-flyer-again` | | Same flyer as Part 1 line 3, no scarf |
| 5 | `04-cal-smile` | ✅ | Cal's smile holding a beat too long, eyes not blinking |
| 6 | `05-whistle` | | Tess blowing her orange whistle, sfx three blasts |
| 7 | `06-cal-backs-away` | | Cal's kind face gone blank, stepping backward |
| 8 | `07-fog-closes` | ✅ | Cal walking backward into the fog until it swallows him |
| 9 | `08-recount` | | Searchers rushing up; Ortiz counting with her pen again, uneasy |
| 10 | `09-hooded-woman` | | A hooded woman beside Tess, seen from the side or behind, face hidden |
| 11 | `10-red-scarf` | ✅ | Her hand pulling Wren's red scarf up over her mouth, Tess's flashlight on it. Hard cut to black |

## Checks before upload
- Each part is under 59 seconds (Part 1 is 123 words, Part 2 is 126). If either runs past about 52 s, tighten pauses before touching lines.
- No end card: both parts cut straight to black.
- Part 2 description has Part 1's real link (no `PART1_ID`).
- No scarf on the flyer; the same red scarf on the selfie and the hooded woman.
- Cal and the hooded woman don't appear before their reveal lines.

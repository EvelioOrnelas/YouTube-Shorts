# Build notes: 0003 The Snow Cabin

For the chat that builds the videos. The story is final: both scripts are written (`part-1/script.json`, `part-2/script.json`). Follow `RULES.md` and the project playbook, and don't change any story lines without the owner's OK.

## What's done / what's not
- Done: cast, outline, both scripts, YouTube metadata (titles, descriptions, tags, pinned comments, playlist name).
- Not done: character reference images, scene stills, AI clips, voices, the build, the upload, the playlist.

## Order of work
1. **Quote the Higgsfield cost for both parts and get the owner's OK** before generating anything (budget: about 20–25 credits per video).
2. Make the character reference images (below) and save them to `characters/`. Record each Higgsfield job id in `story.json` under `cast.<id>.reference_image.higgsfield_job`.
3. Pick the voices (below) and record them in `story.json` under `cast.<id>.tts`.
4. Generate the scene stills and clips for Part 1 using the reference images, record the job ids under `assets` in `part-1/script.json` (same shape as Pinewood Part 1), then build:
   `python3 engine/build.py stories/0003-snow-cabin/part-1/script.json`
5. Do the same for Part 2.
6. Commit the scripts and stills to `main`, then the finished videos to the `videos` branch at `0003-snow-cabin/part-1.mp4` and `part-2.mp4`.
7. Upload both parts as private through Zapier (category 24, not made for kids, AI disclosure No, don't notify subscribers). Create the playlist **"The Snow Cabin"** with Part 1 then Part 2.
8. **Replace `PART1_ID`** in Part 2's description with Part 1's YouTube ID (before uploading Part 2, or update it after).
9. Record both YouTube ids, the playlist id (`youtube_playlist_id`) and the video lengths in `story.json`, set the part statuses, and rerun `python3 engine/catalog.py`.

## Characters (Pixar-style 3D, one reference image each)
| id | Who | Look | Voice | Caption color |
|---|---|---|---|---|
| `nora` | Nora, narrator and lead, 20s | Level-headed young woman, flannel shirt and wool socks, hair tied back, holding a flashlight | Female narrator voice, calm but tense | White |
| `walt` | Grandpa Walt | Gruff, kind old-timer, gray beard, plaid wool coat, trucker cap | Older male, warm and gravelly | Amber |
| `copy` | The Copy | Tall, thin pale shape with Nora's hair and outline, face in shadow, only seen in the bedroom doorway at the very end | No voice of its own (see below) | Pale blue |

**The Copy's voice (important):**
- Part 1 lines 8 and 11 (at the door): use **Walt's exact voice**, captioned as Grandpa. The viewer must not be able to tell it apart from the real one.
- Part 2 line 6 ("Open the door, Nora."): Walt's voice pitched down and wrong, captioned as `copy` ("???").
- Part 2 line 10 ("Nora? Who are you talking to?"): **Nora's exact voice**, captioned as `copy`. This is the final twist.
- The real Grandpa is only ever heard on the phone (phone voice effect).

**Don't show the Copy** until Part 2's final line (rule 6). Before that, only show the door, footprints, shadows.

## Part 1 scenes (11 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | `01-cabin` | | Log cabin in snowy pines at dusk, warm window light |
| 2 | `02-walt-rule` | ✅ | Walt at the door with truck keys, pointing a finger at Nora |
| 3 | `03-truck-leaves` | | Pickup's taillights driving off into heavy snow |
| 4 | `04-bedroom-door` | | Dark bedroom doorway down a hall, sfx creak. **Hidden clue, keep it subtle** |
| 5 | `05-window` | | Nora at a frosty window at midnight, snow stopped |
| 6–7 | `06-footprints` | ✅ | One line of **bare** footprints from the front door to the treeline, moonlit. None coming in |
| 8 | `07-door-knock` | | Front door from inside, the handle, sfx knock |
| 9–10 | `08-phone` | | Phone lighting up "Grandpa" on the kitchen table |
| 11 | `09-door-close` | ✅ | Slow push-in on the door, Nora frozen. Hard cut to black |

## Part 2 scenes (10 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | reuse Part 1 `07-door-knock` / `08-phone` | | "PREVIOUSLY" recap line (`recap: true`). Copy those stills into `part-2/scenes/` or point the line at them |
| 2 | `01-flashlight` | | Nora shining a flashlight through the window onto the snow |
| 3 | `02-prints-curve` | ✅ | The bare prints go into the trees, then curve back to the front door |
| 4 | `03-bare-print` | | Close-up of one bare footprint in snow |
| 5 | `04-nora-realize` | | Nora backing away from the door |
| 6 | `05-door-handle` | | Door handle slowly turning, locked |
| 7 | `06-scratches` | ✅ | Scratch marks on the inside of the wood, sfx scratch, then silence |
| 8 | `07-phone-dark` | | Phone glowing in the dark room |
| 9 | `08-bedroom-door` | | The same bedroom doorway as Part 1 line 4 (same angle), sfx creak |
| 10 | `09-bedroom-shape` | ✅ | The Copy in the bedroom doorway, shaped like Nora, face hidden. Hard cut to black |

## Checks before upload
- Each part is under 59 seconds (Part 1 is about 114 words, Part 2 about 99).
- No end card: both parts cut straight to black.
- Part 2 description has Part 1's real link (no `PART1_ID`).
- The bedroom doorway shot matches in both parts so the payoff lands.

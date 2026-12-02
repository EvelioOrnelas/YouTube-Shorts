# Build notes: 0005 The Neighbor in 4B

For the chat that builds the videos. The story is final: both scripts are written (`part-1/script.json`, `part-2/script.json`). Follow `RULES.md` and the project playbook, and don't change any story lines without the owner's OK.

## What's done / what's not
- Done: cast, outline, story logic, research note, both scripts, YouTube metadata (titles, descriptions, tags, pinned comments, playlist name).
- Not done: character reference images, scene stills, AI clips, voices, the build, the upload, the playlist.

## Order of work
1. **Quote the Higgsfield cost for both parts and get the owner's OK** before generating anything (budget: about 20–25 credits per video).
2. Make the character reference images (below) and save them to `characters/`. Record each Higgsfield job id in `story.json` under `cast.<id>.reference_image.higgsfield_job`.
3. Pick the voices (below) and record them in `story.json` under `cast.<id>.tts`.
4. Generate the scene stills and clips for Part 1 using the reference images, record the job ids under `assets` in `part-1/script.json` (same shape as Snow Cabin Part 1), then build:
   `python3 engine/build.py stories/0005-neighbor-4b/part-1/script.json`
5. Do the same for Part 2.
6. Commit the scripts and stills to `main`, then the finished videos to the `videos` branch at `0005-neighbor-4b/part-1.mp4` and `part-2.mp4`.
7. Upload both parts as private through Zapier (category 24, not made for kids, AI disclosure No, don't notify subscribers). Create the playlist **"The Neighbor in 4B"** with Part 1 then Part 2.
8. **Replace `PART1_ID`** in Part 2's description with Part 1's YouTube ID (before uploading Part 2, or update it after).
9. Record both YouTube ids, the playlist id (`youtube_playlist_id`) and the video lengths in `story.json`, set the part statuses, and rerun `python3 engine/catalog.py`.

## Characters (Pixar-style 3D, one reference image each)
| id | Who | Look | Voice | Caption color |
|---|---|---|---|---|
| `claire` | Claire, narrator and lead, 20s | Young woman in an oversized cardigan and sweatpants, messy bun, holding a folded receipt | Female narrator voice, wry at first, then tight and scared | White |
| `alvarez` | Mrs. Alvarez, building manager, 60s | Warm, tired older woman, reading glasses on a chain, cardigan, big ring of keys always in hand | Older female, kind and soothing, a little evasive | Warm orange |
| `fourb` | 4B (the former tenants of 4A) | Several faint, pale young women standing close together in the dark of a closet, faces soft and in shadow. Only seen in Part 2's final line | Soft layered whisper (see below) | Pale green |

**4B's voice (important):**
- 4B "reads" every note aloud: Part 1 lines 2, 4, 10 and Part 2 line 10.
- Make it **3 young female voices whispering the same line together**, slightly out of sync (generate the line 3 times with different female voices, mix them at low volume with a little reverb). It should sound sweet and friendly, never monstrous. The layering is a quiet hint that 4B is more than one person.
- This is not voice copying: 4B never imitates Claire or Alvarez.

**Don't show 4B** until Part 2's final line (rule 6). Before that, only notes, receipts, the closet door, and darkness.

**The receipts are the clue.** In Part 1, only ever show the blank back of a receipt with handwriting on it. Never show the printed front until Part 2 line 3.

## Part 1 scenes (10 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | `01-note-floor` | ✅ | Hook frame: a folded receipt sliding in under a door at night, onto wooden floorboards. The door is the bedroom closet door (same door as lines 4, 9, 10), but framed tight so it reads as "a door" |
| 2 | `02-note-welcome` | | Claire's hand holding the note, cute handwriting with a little heart, morning light |
| 3 | `03-receipts` | | A small stack of notes on her kitchen counter, all thin curled grocery receipts, handwritten backs facing up. **Hidden clue, keep it casual** |
| 4 | `04-closet-open` | | Claire asleep in bed, the closet door beside the bed gaping open on blackness. Nothing visible inside |
| 5 | `05-alvarez-office` | | Claire at the manager's office door in an old brick building lobby, Mrs. Alvarez at a cluttered desk |
| 6 | `06-alvarez-keys` | ✅ | Alvarez looking away, fiddling with her ring of keys |
| 7 | `07-hallway-wall` | | Fourth-floor hallway: door "4A", and beside it a newer patch of wall with the faint outline of a door frame where 4B was |
| 8 | `08-closet-back` | | Inside Claire's closet, clothes pushed aside, the back wall (fresh paint, slightly different color), sfx sting |
| 9 | `09-receipt-slides` | | The same closet door, now shut, moonlight, a receipt sliding out from the gap underneath, sfx paper slide |
| 10 | `10-closet-dark` | ✅ | Slow push-in on the shut closet door, Claire frozen upright in bed in the foreground. Hard cut to black |

## Part 2 scenes (10 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | reuse Part 1 `09-receipt-slides` / `10-closet-dark` | | "PREVIOUSLY" recap line (`recap: true`). Copy those stills into `part-2/scenes/p1-recap.jpg` or point the line at them |
| 2 | `01-receipts-bed` | | Dozens of receipt notes spread across the bed, Claire's hands flipping them over, lamp light |
| 3 | `02-receipt-names` | ✅ | **Payoff.** Close-up of three receipt fronts: "REWARDS MEMBER: DANA", "RUTH", "MARISOL", different old dates. Text must be legible |
| 4 | `03-show-alvarez` | | Claire holding out the receipts across Alvarez's desk |
| 5–6 | `04-alvarez-pale` | | Alvarez holding the receipts, gone pale, keys still in her other hand |
| 7 | `05-closet-wall` | | Claire standing in the open closet, staring at the painted-over back wall |
| 8 | `06-packing` | | Night, Claire stuffing clothes into a suitcase on the bed, closet door shut behind her |
| 9 | `07-suitcase-note` | | One receipt lying on the closed suitcase, front up: "REWARDS MEMBER: CLAIRE". sfx sting |
| 10 | `08-closet-girls` | ✅ | **First time 4B is shown.** The closet door creaks open a few inches on darkness; faint pale shapes of several young women stand close together inside, faces in shadow. PG-13: eerie, not gory. Hard cut to black |

## Checks before upload
- Each part is under 59 seconds (Part 1 is 107 words, Part 2 is 113 words including the recap).
- No end card: both parts cut straight to black.
- Part 2 description has Part 1's real link (no `PART1_ID`).
- The closet door looks the same in every shot of both parts, so line 1's "door" pays off.
- Receipt fronts are never visible in Part 1; the names are legible in Part 2 line 3 and Claire's name in line 9.

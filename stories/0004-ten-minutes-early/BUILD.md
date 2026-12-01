# Build notes: 0004 Ten Minutes Early

For the chat that builds the videos. The story is final: both scripts are written (`part-1/script.json`, `part-2/script.json`). Follow `RULES.md` and the project playbook, and don't change any story lines without the owner's OK.

This is the first story written under the new research, hook and pacing rules (R1–R4, H1–H5). Target length is **35–48 s per part**. Each part is about 75 words, so it should land around 36–42 s.

## What's done / what's not
- Done: cast, outline, both scripts, YouTube metadata (titles, descriptions, tags, pinned comments, playlist name), `research` notes in `story.json`.
- Not done: character reference images, scene stills, AI clips, Jess's voice pick, voices, the build, the upload, the playlist.

## Order of work
1. **Quote the Higgsfield cost for both parts and get the owner's OK** before generating anything (budget: about 20–25 credits per video). During the free trial (until about 2026-12-02 evening MT), pass `use_unlim: true`.
2. Make the character reference images (below) and save them to `characters/`. Record each Higgsfield job id in `story.json` under `cast.<id>.reference_image.higgsfield_job`.
3. Pick Jess's voice (a young female ElevenLabs voice, clearly different from Ainsley) and record it in `story.json` under `cast.jess.tts`.
4. Make the voices: all narrator lines for a part in one Ainsley job, all of Jess's lines in one job, then split them with `engine/split_audio.py`. Set `"audio": "voice/NN.mp3"` on each line.
5. Generate Part 1's stills and clips using the reference images, record job ids under `assets` in `part-1/script.json` (same shape as Snow Cabin), then build:
   `python3 engine/build.py stories/0004-ten-minutes-early/part-1/script.json`
6. Do the same for Part 2.
7. Commit the scripts and stills to `main`, then the finished videos to the `videos` branch at `0004-ten-minutes-early/part-1.mp4` and `part-2.mp4`. Give Zapier the **commit-SHA raw URL**, because the branch URL can serve a cached old file.
8. Upload both parts as private through Zapier (category 24, not made for kids, AI disclosure No, don't notify subscribers). Create the playlist **"Ten Minutes Early"** with Part 1 then Part 2.
9. **Replace `PART1_ID`** in Part 2's description with Part 1's YouTube ID before uploading Part 2.
10. Record both YouTube ids, the playlist id and the video lengths in `story.json`, set the part statuses, and rerun `python3 engine/catalog.py`.

## Characters (Pixar-style 3D, one reference image each)
| id | Who | Look | Voice | Caption color |
|---|---|---|---|---|
| `lena` | Lena, narrator and lead, late 20s | Dark hair **parted on her left**, olive rain jacket, **watch on her left wrist**, keys on a red lanyard | Ainsley (narrator) | White |
| `jess` | Jess, roommate | Oversized gray hoodie, messy blonde bun, fuzzy socks, **watch on her left wrist** | New: young female ElevenLabs voice, warm and blunt | Pink |
| `mirror` | The Mirror Lena | **Exactly Lena, flipped:** hair parted on the right, watch on the right wrist, lanyard in the left hand. Faint, too-calm smile | Silent: it never speaks | Pale blue |

**The flip is the whole story.** Make the Mirror Lena from Lena's reference image, mirrored, so the face matches perfectly. Every shot of the copy must show at least one flipped detail. At the very end, Jess's watch is on her **right** wrist and she uses her left hand.

**Don't show the Mirror Lena's face clearly** until Part 1 line 8 (rule 6). Before that, it's only seen on the grainy doorbell cam.

## Part 1 scenes (9 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | `01-doorbell-footage` | | **First frame:** fisheye doorbell-cam view of Lena at her front door at night, `9:42 PM` timestamp in the corner. Something must already feel off, so make the figure's face slightly blurred |
| 2 | `02-wave` | ✅ | Same doorbell-cam framing: the figure looks up into the lens and waves **with its left hand** |
| 3 | `03-phone-zoom` | | Over Lena's shoulder: her phone showing the paused clip, raised left hand circled |
| 4 | `04-empty-porch` | | Doorbell-cam view of the empty porch, timestamp reading 9:51 |
| 5 | `05-jess-couch` | | Cozy living room, TV glow, Jess on the couch, **remote in her left hand** (subtle; don't frame on it) |
| 6 | `06-jess-confused` | | Close on Jess, confused, glancing toward the stairs |
| 7 | `07-stairs` | | Dark staircase from below, light on upstairs, sfx creak. Show the **tall hallway mirror** at the top of the stairs (sets up Part 2) |
| 8 | `08-mirror-lena-stairs` | ✅ | **The reveal:** the Mirror Lena walking down the stairs, identical but flipped, small smile |
| 9 | `09-two-lenas` | ✅ | Jess between the two Lenas, looking from one to the other. Hard cut to black |

## Part 2 scenes (9 lines)
| Line | Still | Clip? | Notes |
|---|---|---|---|
| 1 | `p1-recap` | | "PREVIOUSLY" recap (`recap: true`). Copy Part 1's `09-two-lenas` |
| 2 | `01-pens` | | Jess's **right** hand grabbing two pens off the kitchen counter |
| 3 | `02-jess-orders` | | Jess holding out the pens and a notepad, stern |
| 4 | `03-writing` | | Two hands writing side by side: Lena's right hand, the copy's **left** hand |
| 5 | `04-backwards-name` | ✅ | Notepad close-up: "Lena" in normal handwriting, and under it "Lena" perfectly mirror-reversed |
| 6 | `05-into-mirror` | ✅ | The Mirror Lena backing up the stairs into the tall hallway mirror (same mirror as Part 1 line 7); the reflection swallows it |
| 7 | `06-jess-relief` | | Jess sagging against the wall, hand on her chest |
| 8 | `07-jess-smile` | | Jess smiling, a little too still |
| 9 | `08-left-hand-pen` | ✅ | **Final twist:** close on Jess's **left** hand holding out the pen, watch now on her **right** wrist. Hard cut to black |

## Checks before upload
- Each part is 35–48 s (Part 1 about 73 words, Part 2 about 77).
- The first frame of Part 1 is the doorbell-cam footage with the timestamp (H2), not an establishing shot.
- No still holds longer than about 4 s (H3). If a line runs long, split it across two stills.
- No end card: both parts cut straight to black.
- Part 2 description has Part 1's real link (no `PART1_ID`).
- Every Mirror Lena shot shows a flipped detail, and the hallway mirror is visible in Part 1 line 7 and Part 2 line 6.

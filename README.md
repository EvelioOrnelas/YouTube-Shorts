# YouTube-Shorts: scary story series

This repo makes original scary-story YouTube Shorts (9:16, under 60s) that run as **multi-part series**. Every part ends on a cliffhanger and a "Part N tomorrow" end card, and every part after the first opens with a short recap. It uses free tools only: Piper voices, procedurally drawn scenes and character silhouettes, synthesized sound effects, and burned-in captions.

## Layout

- `build.py`: builds one part. Run it as `python3 build.py stories/<series>/<NN>.json out/`.
- `setup.sh`: installs Piper and downloads every voice used by the cast.
- `series/<slug>.json`: the series bible: name, total parts, logline, **cast** (voice, look and caption color for each character), and a part-by-part **outline** with each part's cliffhanger. Read it before writing any part.
- `stories/<slug>/<NN>.json`: one file per part.
- `stories/singles/`: standalone one-off stories (the old format still builds).
- `episodes.json`: the log of every series and episode, with YouTube IDs. It says which part of which series is due next.

The `videos` branch holds only the latest built Short (`latest.mp4`) so Zapier can fetch it for upload. That branch is force-pushed each time.

## Part file format

```json
{
  "id": "02",
  "title": "The Pinewood Motel, Part 2",
  "series": {"slug": "pinewood", "name": "The Pinewood Motel", "part": 2, "total_parts": 5},
  "narrator": "maya",
  "youtube_title": "Room 6 Knew Her Name (Part 2) #shorts #scarystories",
  "description": "...\n\nPart 3 tomorrow. Follow so you don't miss it.\n\n#scarystories #horrorstories #shorts #creepy #series",
  "tags": ["scary stories", "horror stories", "creepy", "shorts", "horror series"],
  "lines": [
    {"text": "Last time: Room 6 called me by name.", "recap": true, "scene": "desk"},
    {"text": "Then the door behind me opened.", "recap": true, "scene": "door", "open": true},
    {"text": "It was Danny.", "scene": "door", "open": true, "chars": [{"who": "danny", "x": 0.5}]},
    {"text": "You look like you saw a ghost.", "speaker": "danny", "scene": "desk", "chars": ["danny"]}
  ]
}
```

### Line fields

- `text`: what is spoken. It's also the caption.
- `speaker`: a cast key such as `hale`. If it's left out, the narrator speaks. Character lines get that character's voice, a colored italic caption and a name tag.
- `voice_fx`: per-line voice tweaks, such as `{"phone": true}` for a voice over the phone line, or `{"whisper": true}`.
- `scene`: one of `motel`, `desk`, `walkway`, `door`, `hallway`, `house`, `phone`, `black`.
  - `motel`: `label` is the sign text.
  - `desk`: `phone_light: true` turns on the red light, and `missing_key: 6` leaves that hook empty.
  - `walkway` and `door`: `label` is the room number. On a `door`, `open: true` shows a dark open doorway.
  - `phone`: `label` is the sender, `body` is up to two lines, and `time` is the clock.
- `chars`: silhouettes in the shot, given as `"hale"` or `{"who": "hale", "x": 0.7, "scale": 0.8}`. A cast member's `figure` is one of `woman`, `man`, `old_man`, `child` or `figure` (a tall, thin entity with glowing eyes).
- `sfx`: `knock`, `ring`, `creak`, `thud` or `whisper`, with an optional count such as `knock3`. A `sting` plays automatically on the cut to the end card.
- `recap`: shows a faded "PREVIOUSLY" flashback. Use it on the first one or two lines of every part after Part 1.

## Writing rules

- Every part has a **recap of 1 to 2 lines** (except Part 1), then **one new development**, then a **cliffhanger as the very last line**. Don't explain the cliffhanger.
- Follow the series outline. If a part changes the plan, update the outline in `series/<slug>.json` in the same commit so later parts stay consistent.
- Don't put a character in a shot before the story reveals them, because that spoils the cliffhanger.
- Aim for 9 to 12 lines and 90 to 130 words. Recap plus story plus the 2.8s end card has to stay under 59s. The build prints the length and warns when it's over.
- The final part's end card says "THE END". Add `"next_tease"` to plug the next series.
- Original stories only, PG-13: no gore, sexual content, self-harm or real people.
- Upload as **private** only. The owner reviews and publishes.

# YouTube-Shorts

This repo makes the scary-story Shorts for the **BloodHound022** channel. Stories run in parts, and every part ends on a cliffhanger.

- **[CATALOG.md](CATALOG.md)**: every story and part, its status, YouTube link, and what's up next.
- **[RULES.md](RULES.md)**: the channel's standing rules. Read them before writing or building.

## Where everything lives

```
YouTube-Shorts/                    (main branch: words and code)
├── CATALOG.md                     status board (generated, don't edit)
├── RULES.md                       channel rules
├── engine/
│   ├── build.py                   script.json → finished .mp4
│   ├── catalog.py                 rebuilds CATALOG.md from every story.json
│   └── setup.sh                   installs the voice engine + voices
└── stories/
    └── 0002-pinewood-motel/       one folder per story
        ├── story.json             the story bible: logline, cast, outline, part statuses
        ├── characters/            character reference notes / images
        ├── part-1/script.json     one folder per part (= one video)
        └── part-2/script.json

videos branch                      (finished videos, same layout)
└── 0002-pinewood-motel/
    ├── part-1.mp4
    └── part-2.mp4
```

| What | Where |
|---|---|
| Story bible, cast, outline, statuses | `stories/<NNNN-slug>/story.json` |
| A part's script | `stories/<NNNN-slug>/part-<N>/script.json` |
| Finished videos | `videos` branch, `<NNNN-slug>/part-<N>.mp4`, recent parts only |
| Every published video, permanently | YouTube (the IDs are in `story.json` and `CATALOG.md`) |
| AI pictures and clips | Higgsfield, one project per story (the project ID is in `story.json`) |

The `videos` branch holds only recent videos and gets rewritten when it's cleaned up, so the repo stays small. YouTube is the permanent archive.

## Making the next video

1. Open `CATALOG.md` and find **Up next**.
2. Read that story's `story.json` (cast, outline) and the previous part's script.
3. Write `part-<N>/script.json` following `RULES.md`.
4. Generate the scene pictures and the 2–3 key clips in Higgsfield, after quoting the cost and getting an OK.
5. Run `bash engine/setup.sh` (first time only), then `python3 engine/build.py stories/<NNNN-slug>/part-<N>/script.json out/`.
6. Watch it. Copy the result to the `videos` branch as `<NNNN-slug>/part-<N>.mp4`, then upload to YouTube with Zapier's **Upload Video** action, using these settings every time:
   - `title`, `description`, `tags` from `script.json`
   - `privacy_status`: `private` · `notify_subscribers`: `false` · `made_for_kids`: `false`
   - `category_id`: `24` (Entertainment). If this is left blank, YouTube files the video under Sports.
   - `default_language` and `default_audio_language`: `en`
7. Add the video to the story's playlist (`youtube_playlist_id` in `story.json`). For a new multi-part story, create the playlist first, as private.
8. Set the part's status and `youtube_id` in `story.json`, run `python3 engine/catalog.py`, and commit.

New stories get the next number: `0003-<slug>`, `0004-<slug>`, and so on.

## script.json format

```json
{
  "id": "0002-2",
  "title": "The Pinewood Motel, Part 2",
  "series": {"name": "The Pinewood Motel", "part": 2, "total_parts": 5},
  "youtube_title": "Room 6 Knew Her Name (Pt 2)",
  "description": "...\n\n#scarystories #horrorstories #shorts #creepy #series",
  "tags": ["scary stories", "horror stories", "creepy", "shorts", "horror series"],
  "lines": [
    {"text": "Last time: Room 6 called me by name.", "recap": true, "scene": "desk"},
    {"text": "It was Danny.", "scene": "door", "open": true, "chars": [{"who": "danny", "x": 0.5}]},
    {"text": "You look like you saw a ghost.", "speaker": "danny", "scene": "desk", "chars": ["danny"]}
  ]
}
```

### Line fields

- `text`: what is spoken. It's also the caption.
- `speaker`: a cast key from `story.json`. If it's left out, the narrator speaks.
- `voice_fx`: per-line voice tweaks, `{"phone": true}` or `{"whisper": true}`.
- `scene`: a drawn set: `motel`, `desk`, `walkway`, `door`, `hallway`, `house`, `phone` or `black`. Scene options:
  - `label`: room number or sign text
  - `open`: door open
  - `phone_light`
  - `missing_key`
  - `body` and `time`: for the `phone` scene
- `chars`: silhouettes in the shot, like `"hale"` or `{"who": "hale", "x": 0.7, "scale": 0.8}`.
- `sfx`: `knock`, `ring`, `creak`, `thud` or `whisper`, with an optional count, like `knock3`.
- `recap`: marks a "PREVIOUSLY" flashback line.

Route B adds an `image` field (an AI still) and a `clip` field (an AI video) per line. They take over from the drawn `scene` when they're present.

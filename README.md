# YouTube-Shorts: nightly scary stories

This repo makes one original scary-story YouTube Short (9:16, under 60s) every night using free tools only: the open-source Piper voice, procedurally drawn night scenes, synthesized ambience and knocks, and burned-in captions.

## Layout

- `build.py`: builds a video from a story file. Run it as `python3 build.py stories/NNN_slug.json out/`.
- `setup.sh`: installs Piper and downloads the narrator voice (`en_US-ryan-high`).
- `stories/`: one JSON file per episode (title, YouTube title, description, tags, and lines with a `scene` and optional `sfx`).
- `episodes.json`: the log of every episode. Check it before writing a new story so premises never repeat.

## Story format

```json
{
  "id": "002",
  "title": "Short Title",
  "youtube_title": "Hook-y title #shorts #scarystories",
  "description": "One-line tease.\n\nA new original scary story every night.\n\n#scarystories #horrorstories #shorts #creepy",
  "tags": ["scary stories", "horror stories", "creepy", "shorts"],
  "lines": [
    {"text": "A sentence of narration.", "scene": "house"},
    {"text": "Someone knocked.", "scene": "door", "sfx": "knock2"}
  ]
}
```

- Scenes: `house`, `door`, `hallway`, `phone`, `black`. The `phone` scene shows a fixed "HOSPITAL" notification, so use it only when that fits the story or the story doesn't show what the message says.
- SFX: `knock1`, `knock2` or `knock3` (that many knocks right after the line).
- Aim for about 9 to 13 lines and 90 to 140 words. The build prints the length and warns when it goes over 59s.

## Rules for stories

- Write original stories only. Don't retell creepypastas, films, books or urban legends closely.
- Open with a hook line, build to one turn, and end on the last line with no explanation afterward.
- Keep it PG-13: no gore, sexual content, self-harm or real people.
- Upload as private only. The owner reviews each video and publishes it.

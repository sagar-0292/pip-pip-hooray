# Pip Pip Hooray: new episode runbook

Each scheduled run makes **one** new Pip and Bo episode and schedules it to go public on YouTube.
Follow these steps in order. Times are IST. Channel: Pip Pip Hooray (kids, Made for Kids).

## Hard rules
- One episode per run. Never publish twice on the same day (check `published.json`).
- Everything is **Made for Kids**: nothing scary, violent or rude, no brand or known characters, no real people; only Pip, Bo and original friends.
- Traditional rhymes: use the public-domain words as written; never copy a modern recording, arrangement or a known songwriter's song.
- If any step can't be finished properly (Chrome not reachable, Suno fails, quality check fails twice), **stop without uploading anything**,
  record the reason in `run_log.md`, push it, and send the owner a short message saying what blocked the run. A skipped day is fine; a broken video is not.
- Never type passwords, never buy credits or change any plan, never change account settings.

## 0. Set up
```bash
cd ~ && [ -d pip-pip-hooray ] || git clone https://github.com/sagar-0292/pip-pip-hooray.git
cd ~/pip-pip-hooray && git pull && ./setup.sh && mkdir -p work
```

## 1. Pick the episode
- Take the first entry in `queue.json` whose `slug` is not in `published.json`.
- Check Chrome: call `tabs_context_mcp`. If it fails, stop (see hard rules).

## 2. Write the episode (lyrics + scenes)
Create `episodes/<slug>/` with:
- **episode.json** in the same shape as `episodes/ep02-bath/episode.json`:
  `title` = `<main_phrase> | Pip and Bo | Kids Songs and Nursery Rhymes` (max 100 characters),
  `short_name`, `topic`, `suno_style` (use `suno_style_default` from queue.json unless the tune needs something gentler, e.g. a lullaby),
  `verses` (each verse = one scene name + its lyric lines, in sung order; first verse is the intro hook, last is the outro ending "Pip-pip hooray!"),
  `description_intro` (first sentence repeats the main search phrase; mention Pip and his puppy Bo and ages 1 to 5),
  `learning_points`, `tags` (main phrase, the supporting phrases, pip and bo, pip pip hooray, kids songs, nursery rhymes, toddler songs), `hashtags`, `playlists`.
- Lyrics: use the queue's `lyrics` if present. Otherwise write them: 4 to 6 short verses, about 90 to 110 seconds sung,
  very simple repeated words, one clear thing learned per verse, a Bo moment as the break, Pip's hook at the start and "Pip-pip hooray!" at the end.
  Traditional rhymes: the traditional words, plus a Pip intro line and outro line.
- **scenes.py**: `from pipkit import *`, a `SCENES` dict of `name -> fn(c, t, lt, dur, f)` (t = song time, lt = time into the verse,
  dur = verse length, f = frame), a module variable `MOUTH = None` with helper `mo(f)` for lip sync (copy from ep02), and `thumbnail(surf, c)`.
  Reuse `engine/pipkit.py` (Pip, Bo, sky, sun, clouds, meadow, beach, garden, house, trees, flowers, butterflies, balloons, birds, confetti,
  stars, hearts, text, bouncy_word, cam, blur_surface, vignette...). Study `episodes/ep02-bath/scenes.py` for the style:
  one new world drawn once per episode, the key word of each verse shown big with `bouncy_word` or a label, Pip singing with `mouth=mo(f)`,
  bouncing on the beat (`beat=pipkit.BEAT_OVERRIDE[0]`), Bo reacting, something new on screen every 2 to 4 seconds, bright saturated colours.
  New animals and props go in scenes.py, drawn in the same shaded, rounded, outlined style.
- Preview the drawings before spending Suno credits:
  `python3 engine/build.py episodes/<slug> - preview`, then **look at** `episodes/<slug>/out/qa_sheet.png` with the Read tool.
  Fix anything wrong: characters cut off, text covering faces, overlapping objects, empty-looking frames, ugly shapes. Repeat until it looks good.

## 3. Make the song on Suno (in the owner's Chrome)
1. Open a new tab at `https://suno.com/create`. If it shows a sign-in page, stop (the owner must sign in himself).
2. Switch to **Custom** mode. Paste the lyrics in Suno format (`[Intro]`, `[Verse 1]`... sections, exactly the episode.json lines).
   Put `suno_style` in the style box and `short_name` as the title. Typing can drop characters: set the fields with JavaScript using the
   native value setter and dispatch an `input` event, then read the fields back and compare.
3. Click **Create** (uses about 10 Suno credits; the owner approved this for scheduled runs). Wait up to 4 minutes for both versions.
4. Open the first version's song page; its address ends in `/song/<id>`. Download in the workspace:
   `curl -sSL -o work/song.mp3 https://cdn1.suno.ai/<id>.mp3`. Check it is 60 to 180 seconds long (`ffprobe`).
   If it is shorter than 60 s, or the analysis below matches fewer than 60% of lines, try the second version.

## 4. Build and check the video
```bash
python3 engine/build.py episodes/<slug> work/song.mp3 all
```
- `sync` prints `lines matched X/Y`: need at least 60% (the rest are placed in between automatically).
- Look at `out/qa_sheet.png` (12 frames across the song) and `out/thumbnail.jpg` with the Read tool. Check: right scene for each verse,
  Pip and Bo fully visible, words readable, nothing broken. Fix scenes.py and re-render (`rm -rf episodes/<slug>/out/shots` first) at most twice.
- Outputs in `episodes/<slug>/out/`: `episode.mp4`, `thumbnail.jpg`, `captions.srt`, `lyrics.txt`, `description.txt`.

## 5. Put the files online (public links for the uploader)
Video and thumbnail go on the `media` branch, which only ever holds the latest episode, so the repo stays small:
```bash
rm -rf /tmp/media && mkdir /tmp/media && cp episodes/<slug>/out/episode.mp4 /tmp/media/<slug>.mp4 && cp episodes/<slug>/out/thumbnail.jpg /tmp/media/<slug>.jpg
cd /tmp/media && git init -q -b media && git add . && git commit -qm "<slug> media" \
  && git push -f https://github.com/sagar-0292/pip-pip-hooray.git media && cd -
```
Links: `https://raw.githubusercontent.com/sagar-0292/pip-pip-hooray/media/<slug>.mp4` and `.jpg`. Check both answer 200 with `curl -sI`.

## 6. Upload to YouTube (Windsor.ai YouTube connector)
1. `upload_video`: video_url = the .mp4 link, title, description = `out/description.txt`, tags, `category_id` "27" (Education),
   `made_for_kids` true, `privacy_status` "private", `publish_at` = today 17:30 IST (`YYYY-MM-DDT17:30:00+05:30`; if that has passed, 30 minutes from now).
   YouTube makes it public at that time.
2. `update_video_thumbnail` with the .jpg link.
3. `add_video_to_playlist` for each playlist in episode.json that has an id in `config.json` (`playlists`: name -> id). Always add "Pip's Learning Songs".
   For a playlist not in config.json, read the channel's playlists with Windsor `get_data` (fields `playlist_id`, `playlist_title`) and save new ids to config.json;
   if it still doesn't exist, create it in YouTube Studio via Chrome during step 7, or skip it.

## 7. Finish in YouTube Studio (Chrome, best effort)
Open `https://studio.youtube.com/video/<video_id>/edit` in a tab and keep it the active tab (Studio stays blank in a background tab).
- "Altered or synthetic content" question: choose **Yes** (the music is AI-generated and is the main focus). Save.
- Subtitles: English, three-dot menu, Upload file, **With timing**, `out/captions.srt` (use the `file_upload` tool on the hidden file input; never click it). Done.
If Studio won't load after two tries, leave these for the owner and say so in the message.

## 8. Record and report
- Append to `published.json`: number, slug, short_name, video_id, published date, Suno song id. Add a line to `run_log.md`.
- `git add -A && git commit -m "<slug> published" && git push` (code, episode.json, scenes.py; `out/` is ignored).
- Close any tabs you opened. Send the owner one short message: episode name, YouTube link, public time, and anything left for him.

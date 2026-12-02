# Instructions for the AI agent

This repo (`Sumanto0e/in-this-town-roblox`) is **the source of truth** for making "In This Town" shorts.
It started from a shared kit zip, but it has been changed a lot since. **Do not use the original kit zip any more,
even if one is attached.** Clone this repo, read this file and `README.md`, and work from here. When you are done,
commit and push your new story files, any engine changes and the finished video back to this repo.

## What changed from the original kit (read this first)

| Area | Original kit | This repo |
|---|---|---|
| Voice | free edge-tts (blocked in cloud sessions) | **Fish Audio** connector, one take of the whole script. **Latest choice: "roblox rant"** (`5355e61fa47849b4bac5a3417837eb58`, the fast Roblox-rant style) with `"pitch": 1.0`. Earlier videos used "Verity" (`711cf3ed00ab441a8f54a45058047b7a`) with `"pitch": 0.805`. Put the id in the story json as `"voice_id"` |
| Word timings | edge-tts word boundaries | `rt_voice_fish.py` (finds the pauses in the take and lines them up with the punctuation; for fast voices that barely pause it uses the N longest pauses, N = number of sentence ends) |
| Faces | the kit's anime eyes, the same for everyone who has the kit | **our own face style** in `rt_faces_city.py` (bean eyes with glints, blush, small mouth). Use it for every new story: `"textures": "rt_faces_city.py"` in the story json |
| Hair / cast | kit hair styles (`spiky`, `short`, `long`, `bun`, `nightcap`, `copcap`) | **`rt_cast.py`**: our own hair styles `bob`, `curtain`, `afro`, `beanie`, `capback`, `buzz`, `pony` (or `none`), plus `glasses`, `hoodie`, `headphones`, `scarf`, `backpack`, `phone`, `cap_front`, `chef_hat`, `party_hat`, `suit`, and props `heart()`, `pigeon()`. Import them (`from rt_cast import ...`) and use new colour combos, not the kit's cast |
| Town | the kit's suburban street + rooms | also **`rt_city.py`**: a modern aesthetic city (glass towers with lit windows, neon shop signs, avenue to the horizon, sunset sky, sun disc, lamps, benches, cars, `E.MOODS["sunset"]`, and midnight: `E.mood("city_night"); city.night()`). Prefer it, or build a new set in the same way |
| Captions font | Segoe UI Black (Windows only) | falls back to Inter Black / DejaVu Sans Bold automatically |
| Render | Blender 5.2 on Windows, 60 fps | also runs with the pip `bpy` module (`pip install bpy==5.2.5`). On a CPU-only machine use `"samples": 4`, `"render_scale": 50`, `"every": 2` (15 fps motion, upscaled to 1080x1920 in finish), which takes about 7–10 s per frame |

## The owner's preferences

- Talks in Indonesian (casual). Videos are in **English**.
- Wants it **fast and cheap**: keep scripts short (about 60–70 words, 15–20 s), one Fish take per video (~300–450 credits, free plan, 500 bytes max per call).
- Wants **original-looking** characters and places, not the kit's defaults, so the videos don't look like everyone else's.
- Likes the aesthetic modern city at sunset (`stories/endless_sunset.*`) and silly + romantic stories with a hook in the first second (`stories/everyone_in_love.*`, about 85 words / 18 s with the fast voice).
- After a video, offer the YouTube / Instagram / TikTok title + description + hashtags (format in README).
- **Every video needs a NEW look.** Before writing the scene file, check the "Videos made so far" table in README.md
  and do not repeat the previous videos' time of day, main set dressing, props, signs or hero design. Change at least:
  the light/mood (sunset, midnight, noon, rain, snow, indoors...), the hero (new colours, hair, accessories), and the
  main props/set pieces (build new ones in the story's `.py` and new textures in the story's own textures script).
  Reusing the engine and `rt_city.py` layout is fine; reusing a previous story's look is not. Add the new look to the README table.
- **Default to the bright style** (README "Bright style"): moving camera every shot (`E.cam_path`, `E.orbit`), wide shots
  with small characters in a clear place, `"look": "bright"`, `"captions": "one"`, `"interp": true`. A dark/moody look
  is fine when the story needs it (night, horror), but the camera still moves.
- The owner's Roblox game is **Nightbay**. Mention it in a video only when the owner asks (e.g. "In this town, Nightbay, ...").

## When the user gives you an idea (or asks you for one)

1. **Write the words** in `stories/<short_name>.json` (copy `stories/endless_sunset.json`).
   - A hook line can come first ("Everyone in my town is in love. Except me."), then the rule: "In this town, ...". Then two or three quick jokes about how people live with the rule.
   - Then "I ...", something goes wrong, a twist. The last line runs straight back into the first, so the short loops ("Because...").
   - One shot per phrase, 11–15 shots. Show the user the lines, then carry on without waiting unless they object.
2. **Make the voice** with the Fish Audio connector: `text_to_speech` with the whole script as one text (max 500 bytes on the free plan) and the story's `voice_id` (default: roblox rant 5355e61fa47849b4bac5a3417837eb58, or whatever voice the user names: find it with `search_voices`). Download `audio_url` to `build/fish_raw.mp3` (the `platform.r2.fish.audio` host is reachable). Never call it twice for the same text.
   Then `python rt_voice_fish.py stories/<name>.json build/fish_raw.mp3 build`, check the printed shot timings, and set `"seconds"` to the voice length + about 0.5 s. Pitch is applied by make.py, or by hand:
   `ffmpeg -i build/vo_original.wav -af "rubberband=pitch=0.805:formant=preserved:pitchq=quality,alimiter=limit=0.89" build/vo.wav`
3. **Write the pictures** in `stories/<name>.py` by copying `stories/everyone_in_love.py` (city, day + night, many props) or `stories/endless_sunset.py` (city) or `stories/floor_is_lava.py` (street + rooms). Change the cast colours/hair/accessories and every shot.
   - Every shot sets the mood, who is on screen (`E.use(...)`), each character's position, pose and face, and the camera.
   - Portrait frames are narrow: keep the action near the camera's line of sight. Change camera height and distance every shot.
   - Swap the face on the beat. Face names are in `FACE_NAMES` (rt_engine.py); in our style `wired` = sparkly star eyes (awe), `mom` = content closed eyes, `c_tired` = exhausted.
   - New signs/posters: draw them in `rt_faces_city.py` (or a new textures script) and point `"textures"` at it. `rainbow_sign(name, text, sub)` makes a rainbow-striped billboard.
   - Scale check: characters are bigger than they look in code. A standing face sits at about z 4.2–4.6 (z 5.2 on the 0.8 crate); for a waist-up two-shot keep the camera 8+ units away at fov ~46, or faces get cut off.
   - A crowd placed with `yaw_to(target - pos)` faces the target; do not add 180.
   - The city's towers start at |y| = 21. Never put a camera at |y| > 19 below rooftop height (about 110): for giants,
     put the camera on the avenue (y about -10..10) and pull it back along x by about 4.5–5x the character's scale.
   - In `rt_suburb.py` the houses start at |y| = 14 (fences at 10.5): keep cameras at |y| < 9 near the ground, and for
     `E.orbit` round someone on the south sidewalk use angles around 180 so the camera stays over the street.
   - To attach something to a hand in world space (balloon strings, leashes), make `ch.grip = ch.hand_pos("R")` in
     `build()`, pose, call `bpy.context.view_layer.update()`, then read `ch.grip.matrix_world.translation`
     (see `Balloon.tie()` in stories/balloon_happy.py).
   - With `E.cam_path`, add a hold key (same camera twice) before a big move, or the move starts at the top of the shot.
   - Characters can change size live: `ch.root.scale = (s,)*3; ch.scale = s` (see `size()` in stories/height_followers.py).
   - Story-only textures: write `stories/<name>_tex.py` that runs `rt_faces_city.py` first (runpy) and then draws its own
     boards; boards have no alpha, so fill the whole image.
   - If `rt_voice_fish.py` matches pauses wrongly (a short line gets 0.5 s for nine syllables), list the start time of
     each sentence-end pause in the story json as `"pauses": [...]` (see stories/height_followers.json).
     Do not end a line with a quote mark (`yells, "Scroll faster!"`): the `!"` is not seen as a sentence end. Write
     `yells: SCROLL FASTER!` instead.
   - Gag shorts with interruptions (two characters cutting each other off): build `vo.wav` + `words.json` yourself from
     the Fish take(s) with a `stories/<name>_voice.py` (see `stories/hus_hus_voice.py`: clips cut by hand, sped up, laid
     over the end of the other line), then run `rt_render.py` and `rt_finish.py` directly instead of `make.py`.
     Scene files can read `build/words.json` / `build/shots.json` to sync motion to syllables.
   - Cloud sessions restart now and then and kill long jobs: render in foreground chunks with `--from/--to` (about 3 s
     of video per call) and check that every even frame exists before `rt_finish.py`.
4. **Textures:** `python rt_faces.py && python rt_faces_city.py`.
5. **Check pictures first:** `python rt_render.py -- stories/<name>.json --stills --scale 50` (or with Blender), then `python rt_sheet.py 6` and look at every `build/stills/_sheet*.jpg`. Common problems seen so far: camera inside a lamp pole / toy chest / bed, median trees blocking the avenue, characters outside the narrow frame, faces facing away or upside down. Fix and re-render only the broken shots with `--only id1,id2`.
6. **Render + finish:** `python make.py stories/<name>.json` (or run `rt_render.py --scale 50 --part 0/2` in the background and then `rt_finish.py`). Long renders: keep checking in the foreground; background jobs die a few minutes after your reply ends.
7. Look at a few frames of `build/FINAL.mp4`, copy it to `videos/<name>.mp4`, send it to the user, then **commit and push** (`build/` is ignored).

## Songs the owner sings (stories/stop_the_wedding.*)

- When the owner sends their own finished song (voice + music), **use it exactly as it is**: only take out the noise
  (`noisereduce`, non-stationary, prop_decrease ~0.7). Do not re-time, stretch, re-mix, add echo or move the music.
  Ask for the final mix instead of trying to sync separate voice + guitar takes yourself.
- `loudnorm` in ffmpeg outputs 192 kHz: always add `aresample=48000` after it when reading raw samples back.
- Lip sync: write per-frame loudness of the dry vocal to `build/mouth.json` and swap rest / sing / shout faces from it.
- Captions are the song's lyrics; with no word timestamps, place them by hand from the phrase gaps.

## Keep the look right

- Roblox-like proportions, strong clothes (light colours are fine in the bright style), texture on every surface, crisp block edges.
- Voice only: no sound effects, no music.
- Keep `rt_engine.py` and `rt_city.py` story-free. Story things go in the story's own `.py`.

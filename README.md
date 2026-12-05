# In This Town kit

Makes a vertical "In This Town" story short in a Roblox-style look from one idea: blocky avatars, a town street, rooms, a free voice and word-by-word captions. Everything is code, so an AI agent can run it from start to finish.

Not affiliated with Roblox. The avatars are our own blocky look-alikes built in Blender, not Roblox's models or clothing.

> **This repo is the maintained version.** It replaces the original kit zip. Agents: read `AGENTS.md` first. It covers the Fish Audio voice, our own faces/hair/city, and the CPU render settings.

## Videos made so far (`videos/`)

| Video | Story files | Look |
|---|---|---|
| `last_one_awake.mp4` | `stories/last_one_awake.*` | the kit's example (kit faces + street) |
| `floor_is_lava.mp4` | `stories/floor_is_lava.*` | street + rooms, lava slab, crates, tall bookshelf |
| `endless_sunset.mp4` | `stories/endless_sunset.*` | **new look**: `rt_city.py` sunset city, `rt_faces_city.py` faces, own hair styles and cast |
| `everyone_in_love.mp4` | `stories/everyone_in_love.*` | city at sunset + midnight, `rt_cast.py` cast, props (bread with veil, mailbox, traffic light, cake, phone with screens), roblox rant voice |
| `balloon_happy.mp4` | `stories/balloon_happy.*` | **carnival at golden hour** (`rt_carnival.py`: turning Ferris wheel + carousel, striped tents, stalls, string lights), a balloon on a string for everyone (height = happiness, `Balloon.tie()` to the hand grip), Grandpa's string followed up into `stratos` / `space` with stars + moon, COTTON CANDY stall, the couple floating up beside the wheel; bright style |
| `lie_snow.mp4` | `stories/lie_snow.*` | **summer suburb at hot noon** (`rt_suburb.py`: pastel houses, picket fences, palms, pools, town hall + podium) hit by snow: personal snow clouds over liars, falling flakes, blizzard on the mayor's crowd, Dad buried into a snowman, the whole town under a snow sheet; ice cream truck, cookie jar, shovel, SUMMER FEST / FREE PIZZA banners; bright style |
| `soulmate_distance.mp4` | `stories/soulmate_distance.*` | **first bright-style video**: `rt_skyline.py` (ultra-tall slim towers, green park, fluffy clouds), bright -> pink twilight -> night, moving camera every shot, glowing 3D distance numbers counting live, brick SCHOOL, beach + parasol, plane cabin, house at night, dark hallway, monster jumpscare; one-word captions, `"look": "bright"`, `"interp": true` |
| `doomscroll.mp4` | `stories/doomscroll.*` | **rainy overcast morning** (`rainy` mood, rain streaks in front of the camera, mirror puddles, umbrellas, briefcases), crane with Grandma in the cab, blocky delivery dog with a pizza box, baby lawyer with OBJECTION! bubble, a dark cosy room (`den` mood: couch, blanket, rainy window, spinning wall clock), phone feed/offer/salary/boss screens, boss with megaphone, cash rain; textures in `stories/doomscroll_tex.py` |
| `hus_hus.mp4` | `stories/hus_hus.*` | **Nightbay beach at dawn** (pink horizon, sea, sand, palms, promenade lamps, wooden NIGHTBAY BEACH sign), TV-host hero with bow tie + mic, shusher in cardigan + glasses, kicked into the sky until she is a twinkle; voice hand-cut from two Fish takes by `stories/hus_hus_voice.py` (no `rt_voice_fish.py`) |
| `height_followers.mp4` | `stories/height_followers.*` | **noon** city (`fl_noon` / `fl_high` moods, no sun disc), cloud layers, airliners, bus, follower badges over heads, +1K/-1K pop-ups, phone screens, WELCOME TO NIGHTBAY sign, characters that grow live to cloud height; textures in `stories/height_followers_tex.py`; hand-picked `"pauses"` |
| `everyone_is_gay.mp4` | `stories/everyone_is_gay.*` | city at sunset, rainbow crosswalk + lamp-pole flags, three-tier wedding cake with two tiny grooms, rainbow confetti, crate stage, `pride_sign` billboard (`rainbow_sign()` in `rt_faces_city.py`), roblox rant voice, 13.8 s |
| `stop_the_wedding.mp4` | `stories/stop_the_wedding.*`, `audio/stop_the_wedding/` | **lakeside wedding at lilac dusk** (`lilac_dusk` / `lilac_close` moods): peach sun disc over a lilac lake, long wooden pier with lanterns, white flower arch, white chairs + string lights, lavender field, tulip field, blossom trees, firefly sparkles, WELCOME REX & MIRA sign; runaway bride Lulu (lilac pony, flower crown, see-through veil, knee-length flared gown), groom Rex carrying her off; bride faces with lashes + big AAAA mouth (`stories/stop_the_wedding_tex.py`), **mouth synced to the owner's singing** (`build/mouth.json`); the owner's OWN song (sung + guitar), only denoised (`stories/stop_the_wedding_voice.py`), Indonesian lyric captions, bright look |

## Key art (stills, no voice)

| Output | Files | How |
|---|---|---|
| `art/rio_nights/`, `art/nightbay/` (Roblox game icon 512/1024 + 1920x1080 thumbnail; the game was renamed from Rio Nights to Nightbay) | `stories/rio_nights_art.py`, `stories/rio_nights_title.py` | `python rt_faces.py && python rt_faces_city.py`, then `python stories/rio_nights_art.py --scale 100 --samples 24` (about 2.5 min on CPU) and `python stories/rio_nights_title.py --name NIGHTBAY --lines NIGHT,BAY` (any title). City at night from a jungle headland: curved bay with beach lamps, hillside houses, mountains, moon. Quick check: `--scale 30 --samples 4` |
| `art/angkot_terakhir/` (Roblox horror game "Angkot Terakhir": icon 1024/512 + 1920x1080 thumbnail, no text) | `stories/angkot_art.py` | `python rt_faces.py && python rt_faces_city.py`, then `python stories/angkot_art.py --scale 100 --samples 20` (about 14 min on a 2-core CPU; quick check `--scale 30 --samples 4`). **Foggy mountain road at night** with world volume fog (`fog()`), a Suzuki Carry style angkot built from scratch (square chrome headlights, slatted grille, raked windshield, route board, sliding door, stripe, rust, mud) with spot-light headlight beams and a sickly green interior, and a pocong (shroud tied at head, neck and feet, sunken eye sockets, glowing eyes, cotton in the nostrils) |

## Added files

| File | What it does |
|---|---|
| `rt_voice_fish.py` | Word timings + pause trimming for one Fish Audio take (`build/fish_raw.mp3`) |
| `rt_faces_city.py` | Our own face sheet (same 16 names) + neon shop signs, LED clock signs, banners, `rainbow_sign(name, text, sub)` rainbow billboards |
| `rt_cast.py` | Our own hair styles, accessories, hearts and pigeons for `rt_engine.Char` |
| `rt_carnival.py` | Amusement park in golden-hour light: Ferris wheel and carousel that turn (`Carnival.spin(t)`), striped tents, food stalls with awnings, string lights, trees, fence; moods `golden`, `stratos`, `space` |
| `rt_suburb.py` | Sunny summer suburb: street with yellow centre line, sidewalks, pastel gable-roof houses with picket fences, mailboxes, palms, backyard pools, town square with a white domed town hall and podium; moods `summer`, `summer_storm` |
| `rt_skyline.py` | Bright park city for the bright style: ultra-tall slim glass towers (gold rings, rooftop platforms, spires), pastel mid-rises with balconies, walkway + lawns + trees + lamps, clouds at every height; moods `bright`, `twilight`, `sky_night`; `Skyline.night(k)` |
| `rt_city.py` | Modern city set: towers with lit window grids, neon storefronts, avenue + median, lamps, benches, crosswalks, sun disc (`City.set_sun(k)`), `City.night()` / `windows(k)` / `lamps(k)`, `car()` hatchbacks, `sunset` and `city_night` moods |

Own-song shorts (the owner sings): put the recordings in `audio/<name>/`, build `vo.wav` + `words.json` + `mouth.json` with `stories/<name>_voice.py` (see `stories/stop_the_wedding_voice.py`: use the owner's own mix as is, only denoise it), then run `rt_render.py` and `rt_finish.py`.

Story json extras: `"pauses"` (hand-picked sentence-end pause times for `rt_voice_fish.py`), `"voice_id"` (Fish voice), `"pitch"` (Fish voice pitch factor, 0.805), `"render_scale"` (50 on CPU), `"every"` (2 = render every other frame), `"textures"` (extra texture script).

## Quick start in a Linux / cloud session (no Blender install)

```bash
pip install --break-system-packages edge-tts numpy opencv-python-headless pillow skia-python "bpy==5.2.5" librosa
# voice: make build/fish_raw.mp3 with the Fish Audio connector (see AGENTS.md), then
python make.py stories/endless_sunset.json
```

## Bright style (since `soulmate_distance`)

Learned from a reference short the owner liked (bright "rich town" style). What makes it look good, and how to get it here:

- **The camera always moves**: every shot is a crane, orbit, drone or tracking move, about 1–2 s each. Use
  `E.cam_path(t, T, [(u, pos, target, fov), ...])` and `E.orbit(t, T, centre, radius, height, a0, a1)`.
- **Small people, big places**: mostly wide shots; close-ups only for reactions. A clear, different place for each line.
- **Bright and saturated**: `"look": "bright"` in the story json (little bloom, no vignette, more saturation, sharpen),
  light clothes are fine, blue sky + big clouds (`rt_skyline.py`, moods `bright` / `twilight` / `sky_night`).
- **Vertical design**: tall slim towers fill the 9:16 frame; look up at them from low cameras.
- **Smooth 30 fps**: keep `"every": 2` (render time) and add `"interp": true`: the skipped frames are made by optical flow.
- **One word at a time**: `"captions": "one"` (big lime-yellow word mid-screen).

## Posting template (YouTube Shorts / IG Reels / TikTok)

- **YouTube title:** `In This Town, <the rule> <emoji> #shorts`. Description: two-line setup, the twist as a cliffhanger, a question for comments, then `#shorts #inthistown #robloxanimation #roblox #animation #storytime #funny`.
- **Instagram:** a hook line, a "watch till the end (then again 🔁)" line, a comment prompt, then 8–10 hashtags.
- **TikTok:** one short lowercase line + `#inthistown #roblox #robloxanimation #fyp`, plus on-screen cover text.
- Pinned comment everywhere: `wait… did you notice the video loops? 👀🔁`. Turn on the AI-content label (the voice is AI).

## What you need

- Windows
- Python 3.10, then in this folder: `pip install -r requirements.txt`
- Blender 5.2 at `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (or set the `BLENDER` environment variable to your blender.exe)
- ffmpeg on the PATH
- Internet for step 1 only (the free voice)

## Make the example clip

In this folder:

```bash
python make.py stories/last_one_awake.json
```

The video lands in `build\FINAL.mp4`. Add `--preview` for a half-size check first.

## The four steps (make.py runs them in order)

| Step | File | What it does |
|---|---|---|
| 1 | `rt_voice.py` | Speaks the lines with a free edge-tts voice, one sentence at a time, removes the dead air between sentences, speeds up until it fits the length. Writes `build\vo.wav` and `build\words.json` (start and end of every word). |
| 2 | `rt_faces.py` | Draws the face sheet (16 expressions), the clock face, signs and posters into `build\tex\`. |
| 3 | `rt_render.py` | Run by Blender. Builds the town and the cast from `rt_engine.py`, then calls the story's shot functions once per frame and renders to `build\frames\`. |
| 4 | `rt_finish.py` | Glow, contrast, vignette, speed lines on the hook, captions, then the mp4 with the voice. |

`rt_engine.py` is the 3D kit itself: materials with surface texture, the blocky avatar (`Char`), the street (`Street`), a room (`Room`), lighting moods and the camera. `rt_sheet.py` tiles check stills.

## Make a new clip from one idea

A story is two files with the same name in `stories\`.

**1. `stories\my_story.json`: the words.** One entry per shot. Each `line` is what the narrator says during that shot. Keep to the format the real shorts use:

- First line states the rule: "In this town, ..."
- Then two or three quick examples of how people live with the rule (the jokes)
- Then "I ..." and what happened to the narrator
- A last line that runs back into the first, so the video loops
- About 75 words for 20 seconds, one shot per phrase (a cut about every 1.2 seconds)

Settings in the same file: `voice`, `rate` (starting speed), `seconds`, `fps`, and `fx.flash_into` (shot ids that start with a white flash).

**2. `stories\my_story.py`: the pictures.** It needs:

- `build()`: make the sets and the cast once, return them in an object
- `reset(C)`: called before every frame, parks props and lights
- one function per shot id, `def my_shot(C, t, T)`, where `t` is seconds since the shot started and `T` its length
- `SHOTS = {...}` mapping ids to those functions

Inside a shot function you always set four things:

```python
E.mood("day")                              # day, dusk, night, room, room_dusk, room_night
E.use("street", "hero", *C.always)         # which sets and characters are on screen
hero.at(x, y, 0, yaw=90); hero.face("scared")
hero.pose(head=(nod, turn, tilt), aL=(swing, lift), aR=(swing, lift), lL=20, lR=-20)
E.cam((x, y, z), (look_x, look_y, look_z), fov)
```

Copy `stories\last_one_awake.py` and change the shots. `hero.walk(phase)` and `hero.run(phase)` give walk and run cycles. `pop(t, start)` gives the snappy pose change, `ease(...)` a smooth move.

**3. Check before the full render.** First make the voice and the textures (the stills need their timings and faces):

```bash
python rt_voice.py stories/my_story.json
python rt_faces.py
```

Then render three small stills per shot (about 15 seconds) and tile them:

```bash
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup --python rt_render.py -- stories/my_story.json --stills --scale 50
python rt_sheet.py 9
```

Look at `build\stills\_sheet0.jpg` and fix what is wrong. Then run `make.py`.

## Rules that keep it looking like the real shorts

Measured on 13 real shorts:

- Roblox proportions: head about two thirds of the torso width. Big heads and huge round eyes look like a toddler show.
- Dark clothes and dark or strong-coloured hair. The frame needs real blacks.
- Every surface has texture (brick, siding, planks, fabric, grass). Flat pastel paint looks childish.
- Crisp block edges. Soft rounded edges look like a toy.
- One shot per phrase, about 1.2 seconds. Change the camera height and distance every shot.
- The face does the acting: swap the drawn face on the beat.
- Captions: two or three words, white with a black edge, the spoken word yellow, below the face.
- Voice only. No sound effects and no home-made music.

## Known limits

- The voice is edge-tts `en-US-AndrewNeural`, a free stand-in for testing. Record your own voice before you publish.
- `build\` is working output and can be deleted at any time; `make.py` rebuilds it.

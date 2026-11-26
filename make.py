"""One command for the whole clip:   python make.py stories/<story>.json [--preview]
Runs the four steps in order and prints how long each took (also saved to build/timings.json).
  1 voice     "voice": "fish:<name>"  -> rt_voice_fish.py on build/fish_raw.mp3 (made beforehand with the
                                         Fish Audio connector, see AGENTS.md), then the pitch shift in "pitch"
              any other voice           -> rt_voice.py (free edge-tts, needs internet)
  2 textures  rt_faces.py, then the story's own "textures" script if it has one (e.g. rt_faces_city.py)
  3 render    Blender (or the bpy module). "render_scale" (default 100) and "every" (default 1; 2 = every
              other frame, i.e. 15 fps motion on a 30 fps clip) keep CPU-only machines practical.
  4 finish    captions, glow, mp4 (scales small frames up to 1080x1920)
--preview renders at half size (about a quarter of the time)."""
import sys, os, json, time, subprocess, glob, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")


def blender_cmd():
    """Real Blender if we have it, else the pip `bpy` module run with plain Python."""
    if os.path.exists(BLENDER) or shutil.which(BLENDER): return [BLENDER, "-b", "--factory-startup", "--python"]
    return [sys.executable]


def run(name, cmd, timings):
    t = time.time(); print(f"--- {name}", flush=True)
    subprocess.check_call(cmd, cwd=HERE); timings[name] = round(time.time() - t, 1); print(f"    {timings[name]} s", flush=True)


def main():
    story_path = sys.argv[1]; preview = "--preview" in sys.argv; timings = {}
    story = json.load(open(os.path.join(HERE, story_path), encoding="utf-8"))
    voice = story.get("voice", "")
    if voice.startswith("fish:"):
        raw = os.path.join(HERE, "build", "fish_raw.mp3")
        if not os.path.exists(raw): raise SystemExit("build/fish_raw.mp3 is missing: make the voice with Fish Audio first (AGENTS.md, step 3)")
        run("1 voice", [sys.executable, "rt_voice_fish.py", story_path, raw, "build"], timings)
        pitch = float(story.get("pitch", 0.805))
        if abs(pitch - 1) > 1e-3:
            shutil.copy(os.path.join(HERE, "build", "vo.wav"), os.path.join(HERE, "build", "vo_original.wav"))
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", "build/vo_original.wav", "-af",
                                   f"rubberband=pitch={pitch}:formant=preserved:pitchq=quality,alimiter=limit=0.89", "-ar", "48000", "build/vo.wav"], cwd=HERE)
    else:
        run("1 voice", [sys.executable, "rt_voice.py", story_path], timings)
    run("2 textures", [sys.executable, "rt_faces.py"], timings)
    if story.get("textures"): run("2b story textures", [sys.executable, story["textures"]], timings)
    for f in glob.glob(os.path.join(HERE, "build", "frames", "f_*.jpg")): os.remove(f)   # never mix old frames into a new clip
    t = time.time(); print("--- 3 render", flush=True)
    scale = 50 if preview else int(story.get("render_scale", 100)); every = int(story.get("every", 1))
    base = blender_cmd() + ["rt_render.py", "--", story_path, "--scale", str(scale)]
    if every > 1: procs = [subprocess.Popen(base + ["--part", f"0/{every}"], cwd=HERE, stdout=subprocess.DEVNULL)]
    elif preview: procs = [subprocess.Popen(base, cwd=HERE, stdout=subprocess.DEVNULL)]
    else: procs = [subprocess.Popen(base + ["--part", f"{k}/2"], cwd=HERE, stdout=subprocess.DEVNULL) for k in range(2)]
    for p in procs:
        if p.wait() != 0: raise SystemExit("Blender failed; run the rt_render.py command by hand to see why")
    timings["3 render"] = round(time.time() - t, 1); print(f"    {timings['3 render']} s", flush=True)
    run("4 finish", [sys.executable, "rt_finish.py", story_path] + (["--preview"] if preview else []), timings)
    json.dump(timings, open(os.path.join(HERE, "build", "timings.json"), "w"), indent=1)
    print("done:", os.path.join(HERE, "build", "preview.mp4" if preview else "FINAL.mp4"))


if __name__ == "__main__":
    main()

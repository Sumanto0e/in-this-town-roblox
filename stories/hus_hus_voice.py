"""Builds build/vo.wav + build/words.json for hus_hus from ONE Fish dialogue take (build/hus_raw.mp3),
plus build/hus2_raw.mp3 (the HUS bursts + scream, same roblox rant voice). Clips were cut by hand:
each single "hus" is trimmed, sped up and boosted, then the bursts are packed tight and laid OVER the end of
the narrator's "In this..." so it sounds like she cuts him off. Every round is faster than the last.
    python stories/hus_hus_voice.py"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE)
SR = 48000; B = "build"

raw = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"{B}/hus_raw.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32)


def clip(t0, t1): return raw[int(t0 * SR):int(t1 * SR)].copy()


def tight(x, thr=0.03):
    """Trim quiet head/tail."""
    e = np.abs(x); idx = np.where(e > thr * e.max())[0]
    return x[max(0, idx[0] - 200):idx[-1] + 400] if len(idx) else x


def tempo(x, k):
    if abs(k - 1) < 1e-3: return x
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={k}", "-f", "f32le", "-"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def fade(x, a=0.004, b=0.012):
    na, nb = int(a * SR), int(b * SR); x = x.copy()
    x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x


def punch(x, gain=1.0):
    """Louder, flatter: soft-clip so every hus hits hard."""
    x = x / (np.abs(x).max() + 1e-9) * gain
    return np.tanh(x * 1.8) / np.tanh(1.8)


def burst(singles, k, gap):
    """Pack single hus clips tightly; returns audio and the onset of each hus."""
    out, ons, t = [], [], 0.0
    for s in singles:
        h = fade(punch(tempo(tight(s), k), 1.0)); ons.append(t); out.append(h); t += len(h) / SR
        out.append(np.zeros(int(gap * SR), np.float32)); t += gap
    return np.concatenate(out[:-1]), ons


# Narrator lines come from the dialogue take (speaker 0 = roblox rant). The HUS bursts and the scream come from a
# second, short roblox-rant take (build/hus2_raw.mp3, drama-3 model with <fast> tags), so both characters share the voice.
hus = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"{B}/hus2_raw.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32)
def hclip(t0, t1): return hus[int(t0 * SR):int(t1 * SR)].copy()

N1 = fade(tight(clip(0.07, 1.23)))                       # In this town, Nightbay...
N1a = fade(tight(clip(0.07, 0.67)))[: int(0.52 * SR)]     # In this town—
N2 = fade(tight(clip(4.15, 4.55)))[: int(0.29 * SR)]      # In this—
N3 = fade(tight(clip(6.11, 6.51)))[: int(0.26 * SR)]      # In this—
N2s = fade(N2[: int(0.13 * SR)], 0.002, 0.01)             # In—
N4 = fade(tight(clip(9.31, 9.70)))[: int(0.19 * SR)]      # In th—


def grp(*spans, k=1.12):
    parts = [fade(tight(hclip(a, b))) for a, b in spans]
    x = np.concatenate([np.concatenate([q, np.zeros(int(0.02 * SR), np.float32)]) for q in parts])
    return fade(punch(tempo(x, k), 1.0), 0.002, 0.01)


G1 = grp((0.10, 0.63)); G2 = grp((0.81, 1.34)); G3 = grp((1.54, 2.18), (2.40, 3.09), k=1.2)
G5 = grp((3.28, 3.67), k=1.15); G6 = grp((3.89, 4.43), k=1.2)
GK = grp((0.81, 1.34), k=1.25); GK = fade(GK[: int(len(GK) * 0.62)], 0.002, 0.004)       # HUS HU— (kicked mid-hus)
sc = fade(tight(hclip(4.64, 6.15)), 0.003, 0.3); sc = sc / np.abs(sc).max() * 0.95
sc = sc * np.linspace(1.0, 0.12, len(sc)) ** 1.3                                          # flying up and away

total = 16.0; mix = np.zeros(int(total * SR), np.float32)
words = []


def place(x, t):
    i = int(t * SR); mix[i:i + len(x)] += x[: len(mix) - i]; return t + len(x) / SR


def add_words(ws, t0, t1, shot):
    w = np.array([len(x) + 1.5 for x in ws]); c = np.concatenate([[0], np.cumsum(w)]) / w.sum() * (t1 - t0) + t0
    for k, x in enumerate(ws): words.append({"t0": round(c[k], 3), "t1": round(c[k + 1], 3), "word": x, "shot": shot})


OVER = 0.07      # each burst starts this much before the narrator's clip ends, so it cuts him off
rounds = [(N1, ["In", "this", "town,", "Nightbay—"], G1, 3, 0.40),
          (N2, ["In", "this—"], G2, 3, 0.34),
          (N3, ["In", "this—"], G3, 4, 0.28),
          (N2s, ["In—"], G5, 2, 0.24),
          (N1a, ["In", "this", "town—"], G6, 3, 0.20),
          (N4, ["In", "th—"], GK, 2, None)]
t = 0.03; shot = 0
for nar, nw, g, nh, beat in rounds:
    e = place(nar, t); add_words(nw, t, e, shot); shot += 1
    t = e - OVER; e = place(g, t)
    hw = ["HUS!"] * nh if beat is not None else ["HUS!", "HU—"]
    add_words(hw, t, e, shot); shot += 1
    t = e + (beat or 0)
kick = e
t = e + 0.10; e = place(sc, t); add_words(["AAAAAAAAAH!"], t, e, shot); shot += 1
t = e + 0.45; e = place(N1, t); add_words(["In", "this", "town,", "Nightbay."], t, e, shot)
end = e + 0.5
mix = mix[: int(end * SR)]; mix = mix / np.abs(mix).max() * 0.89
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{B}/vo.wav"], input=mix.astype(np.float32).tobytes(), check=True)
json.dump({"voice": "fish:roblox rant (hand-cut)", "rate": "hand", "duration": len(mix) / SR, "kick": round(kick, 3), "words": words},
          open(f"{B}/words.json", "w"), indent=1)
print("vo.wav %.2f s, kick at %.2f" % (len(mix) / SR, kick))
for w in words: print("  %5.2f-%5.2f  shot %d  %s" % (w["t0"], w["t1"], w["shot"], w["word"]))

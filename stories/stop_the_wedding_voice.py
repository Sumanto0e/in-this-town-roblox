"""Builds build/vo.wav + build/words.json + build/mouth.json for stop_the_wedding.
  audio/stop_the_wedding/final_mix.m4a  the owner's own finished song (singing + guitar, mixed by the owner): used AS IS,
                                        only the hiss is taken out (noise reduction, nothing else)
  audio/stop_the_wedding/voice.aac      the dry singing take (same take, starts 0.61 s later): only used to drive the mouth
Lyric times were placed by hand from the phrase gaps of the dry take.
    python stories/stop_the_wedding_voice.py"""
import os, json, subprocess, numpy as np
import noisereduce as nr
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE)
B = "build"; A = "audio/stop_the_wedding"; SR = 44100
SHIFT = -0.61         # dry take time + SHIFT = time in the final mix (found by cross-correlation, constant over the song)


def load(p, ch=2):
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]), np.float32)
    return x.reshape(-1, ch).T.copy()


mix = load(f"{A}/final_mix.m4a")
clean = nr.reduce_noise(y=mix, sr=SR, stationary=False, prop_decrease=0.7, n_fft=2048).astype(np.float32)
TOTAL = clean.shape[1] / SR
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", f"{B}/vo.wav"],
               input=np.clip(clean.T, -1, 1).astype(np.float32).tobytes(), check=True)

# lyrics in dry-take time: (shot, t0, t1, text). "" = a held note with no caption (the shot still needs a start time)
LY = [(0, 0.85, 3.1, "nggak.."), (0, 3.5, 5.9, "jangan.."),
      (1, 5.95, 7.8, "AAAAAAA!!"),
      (2, 7.9, 10.1, "kagak usah buang waktu"),
      (3, 10.2, 12.1, "buat ngegalau"),
      (4, 12.3, 13.4, "tanda bahaya"), (4, 13.45, 14.5, "udah jelas"),
      (5, 14.6, 16.1, "STOP NIKAHNYA!"),
      (6, 16.2, 17.7, ""),
      (7, 17.8, 19.9, "JANGAN KAWIN!!"),
      (8, 20.0, 21.3, ""),
      (9, 21.5, 24.4, "biarpun catering dah lunas"), (9, 24.5, 26.6, "tamu nungguin"),
      (10, 26.75, 28.75, "mending lu kabur"), (10, 28.8, 30.6, "atau nyesel"),
      (11, 30.85, 32.2, "STOP NIKAHNYA!"),
      (12, 32.35, 34.3, "JANGAN KAWIN!!"),
      (13, 34.35, 36.0, "")]
words = []
for shot, t0, t1, text in LY:
    t0, t1 = t0 + SHIFT, min(t1 + SHIFT, TOTAL - 0.05)
    ws = text.split() or [""]
    w = np.array([len(x) + 1.5 for x in ws]); c = np.concatenate([[0], np.cumsum(w)]) / w.sum() * (t1 - t0) + t0
    for k, x in enumerate(ws): words.append({"t0": round(c[k], 3), "t1": round(c[k + 1], 3), "word": x, "shot": shot})
json.dump({"voice": "owner's own song (final mix), denoised", "rate": "hand", "duration": TOTAL, "words": words}, open(f"{B}/words.json", "w"), indent=1)

# mouth: dry-take loudness per 1/30 s on the final-mix timeline (0..1), for lip sync in the scene file
v = load(f"{A}/voice.aac", 1)[0]; v = v / np.abs(v).max()
hop = SR // 30; lead = int(-SHIFT * SR); v = v[lead:]
e = np.array([np.sqrt((v[i:i + hop] ** 2).mean()) for i in range(0, len(v) - hop, hop)])
db = 20 * np.log10(e + 1e-6); m = np.clip((db + 36) / 20, 0, 1)
json.dump({"fps": 30, "open": [round(float(x), 3) for x in m]}, open(f"{B}/mouth.json", "w"))
print("vo.wav %.2f s (final mix, denoised only)" % TOTAL)

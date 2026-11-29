import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
spans = [(float(a), float(b)) for a, b in (s.split("-") for s in sys.argv[1:])]
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
out = json.load(open("work/retx.json")) if __import__("os").path.exists("work/retx.json") else {}
for a, b in spans:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", "work/voz.mp3", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32), language="es", word_timestamps=True, beam_size=5, vad_filter=False)
    ws = [{"w": w.word, "s": round(w.start + a, 2), "e": round(w.end + a, 2)} for s in segs for w in s.words]
    out[f"{a}-{b}"] = ws
    print(a, b, " ".join(f"{x['w'].strip()}@{x['s']}" for x in ws), flush=True)
json.dump(out, open("work/retx.json", "w"), ensure_ascii=False, indent=0)
